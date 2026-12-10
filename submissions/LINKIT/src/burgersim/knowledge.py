"""The knowledge base the municipal helpdesk answers from.

It combines the uploaded source files with the text files of a government git
repository. Everything becomes llama-index documents, which the helpdesk agent's
semantic memory indexes for retrieval.
"""

import io
import os
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

import docx2txt
from llama_index.core import Document
from pypdf import PdfReader


class KnowledgeBaseError(Exception):
    """Raised when a source file or the codebase cannot be read."""


@dataclass(frozen=True)
class SourceFile:
    name: str
    content: bytes


@dataclass(frozen=True)
class KnowledgeBase:
    documents: list[Document]
    source_names: list[str]
    codebase_files: int
    codebase_files_skipped: int

    @classmethod
    def empty(cls) -> "KnowledgeBase":
        return cls(documents=[], source_names=[], codebase_files=0, codebase_files_skipped=0)

    def is_empty(self) -> bool:
        return not self.documents

    def describe(self) -> str:
        parts = []
        if self.source_names:
            parts.append(f"{len(self.source_names)} bronbestand(en)")
        if self.codebase_files:
            text = f"{self.codebase_files} bestanden uit de codebase"
            if self.codebase_files_skipped:
                text += f" ({self.codebase_files_skipped} overgeslagen vanwege de limiet)"
            parts.append(text)
        return ", ".join(parts) if parts else "geen bronnen"


class SourceFileReader:
    """Extracts plain text from an uploaded pdf, docx, txt or md file."""

    def read(self, source: SourceFile) -> Document:
        text = self._text_of(source).strip()
        if not text:
            raise KnowledgeBaseError(f"Bronbestand {source.name} bevat geen leesbare tekst.")
        return Document(
            text=text,
            metadata={"file_name": f"bron: {source.name}", "semantic_memory_id": source.name},
        )

    def _text_of(self, source: SourceFile) -> str:
        suffix = Path(source.name).suffix.lower()
        if suffix == ".pdf":
            reader = PdfReader(io.BytesIO(source.content))
            return "\n\n".join(page.extract_text() or "" for page in reader.pages)
        if suffix == ".docx":
            return docx2txt.process(io.BytesIO(source.content))
        if suffix in (".txt", ".md"):
            return self._decode(source)
        raise KnowledgeBaseError(f"Bestandstype van {source.name} wordt niet ondersteund.")

    def _decode(self, source: SourceFile) -> str:
        try:
            return source.content.decode("utf-8")
        except UnicodeDecodeError as error:
            raise KnowledgeBaseError(
                f"Bronbestand {source.name} is geen UTF-8-tekst."
            ) from error


@dataclass(frozen=True)
class CodebaseSelection:
    documents: list[Document]
    skipped: int


class CodebaseReader:
    """Shallow-clones a repository and keeps the files a helpdesk could learn from.

    Documentation and rule files (such as Gherkin features and YAML) come first,
    then source code, within limits that keep embedding time and cost bounded.
    Within each group smaller files go first: large files are usually generated
    or test data, and many small files cover more distinct rules.
    """

    CLONE_TIMEOUT_SECONDS = 120
    DOC_SUFFIXES = (".md", ".rst", ".adoc", ".txt")
    RULE_SUFFIXES = (".feature", ".yaml", ".yml", ".json", ".toml")
    CODE_SUFFIXES = (".py", ".ts", ".js", ".java", ".cs", ".go", ".rb", ".kt", ".php")
    SKIPPED_DIRECTORIES = {
        ".git", ".github", "node_modules", "vendor", "dist", "build", "target",
        ".venv", "venv", "__pycache__", ".idea", ".vscode",
        "test", "tests", "__tests__", "testdata", "fixtures",
    }
    SKIPPED_FILES = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock", "uv.lock"}
    MAX_FILE_BYTES = 100_000
    MAX_FILES = 300
    MAX_TOTAL_CHARACTERS = 2_000_000

    def read(self, url: str) -> CodebaseSelection:
        with tempfile.TemporaryDirectory(prefix="burgersim-codebase-") as directory:
            root = Path(directory) / "repo"
            self._clone(url, root)
            return self._select(root)

    def _clone(self, url: str, target: Path):
        # Only https and ssh: no local paths or ext:: helpers from user input,
        # and never wait for a password or host-key prompt.
        command = [
            "git",
            "-c", "protocol.allow=never",
            "-c", "protocol.https.allow=always",
            "-c", "protocol.ssh.allow=always",
            "clone", "--depth", "1", "--single-branch", "--quiet", url, str(target),
        ]
        environment = os.environ | {
            "GIT_TERMINAL_PROMPT": "0",
            "GIT_SSH_COMMAND": "ssh -o BatchMode=yes",
        }
        try:
            subprocess.run(
                command,
                env=environment,
                capture_output=True,
                text=True,
                timeout=self.CLONE_TIMEOUT_SECONDS,
                check=True,
            )
        except subprocess.TimeoutExpired as error:
            raise KnowledgeBaseError(
                f"Klonen van {url} duurde langer dan {self.CLONE_TIMEOUT_SECONDS} seconden."
            ) from error
        except subprocess.CalledProcessError as error:
            raise KnowledgeBaseError(
                f"Klonen van {url} is mislukt: {error.stderr.strip()}"
            ) from error

    def _select(self, root: Path) -> CodebaseSelection:
        candidates = sorted(self._candidates(root), key=lambda path: self._priority(root, path))
        documents: list[Document] = []
        total_characters = 0
        for path in candidates:
            if len(documents) >= self.MAX_FILES:
                break
            text = self._text_of(path)
            if text is None or total_characters + len(text) > self.MAX_TOTAL_CHARACTERS:
                continue
            relative = path.relative_to(root).as_posix()
            documents.append(
                Document(
                    text=f"Bestand {relative} uit de codebase:\n\n{text}",
                    metadata={
                        "file_name": f"codebase: {relative}",
                        "semantic_memory_id": relative,
                    },
                )
            )
            total_characters += len(text)
        return CodebaseSelection(documents=documents, skipped=len(candidates) - len(documents))

    def _candidates(self, root: Path) -> list[Path]:
        suffixes = self.DOC_SUFFIXES + self.RULE_SUFFIXES + self.CODE_SUFFIXES
        found = []
        for directory, subdirectories, files in os.walk(root):
            subdirectories[:] = [d for d in subdirectories if d not in self.SKIPPED_DIRECTORIES]
            for name in files:
                path = Path(directory) / name
                if (
                    path.suffix.lower() in suffixes
                    and name not in self.SKIPPED_FILES
                    and not path.is_symlink()
                    and path.stat().st_size <= self.MAX_FILE_BYTES
                ):
                    found.append(path)
        return found

    def _priority(self, root: Path, path: Path) -> tuple[int, int, str]:
        suffix = path.suffix.lower()
        if suffix in self.DOC_SUFFIXES:
            group = 0
        elif suffix in self.RULE_SUFFIXES:
            group = 1
        else:
            group = 2
        return group, path.stat().st_size, path.relative_to(root).as_posix()

    def _text_of(self, path: Path) -> str | None:
        """Returns the file's text, or None for files that are not UTF-8 text."""
        content = path.read_bytes()
        if b"\x00" in content:
            return None
        try:
            text = content.decode("utf-8").strip()
        except UnicodeDecodeError:
            return None
        return text or None


class KnowledgeBaseBuilder:
    def __init__(self):
        self._source_reader = SourceFileReader()
        self._codebase_reader = CodebaseReader()

    def build(self, sources: list[SourceFile], codebase_url: str | None) -> KnowledgeBase:
        documents = [self._source_reader.read(source) for source in sources]
        codebase = (
            self._codebase_reader.read(codebase_url)
            if codebase_url
            else CodebaseSelection(documents=[], skipped=0)
        )
        return KnowledgeBase(
            documents=documents + codebase.documents,
            source_names=[source.name for source in sources],
            codebase_files=len(codebase.documents),
            codebase_files_skipped=codebase.skipped,
        )

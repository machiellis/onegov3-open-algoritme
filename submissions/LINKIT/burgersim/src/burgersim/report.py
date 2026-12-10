"""A PDF report of one run, with everything the app shows and the run's settings.

Each run is saved in the reports folder, so earlier runs can be compared and
shared without the app. The report holds the letter and the simulated answers,
which is why that folder stays out of version control.
"""

import re
from dataclasses import dataclass
from datetime import datetime
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

import reportlab
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Flowable,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from burgersim.helpdesk import HelpdeskCall
from burgersim.runlog import StepTiming
from burgersim.troupe import FindingGroups, PersonaReaction
from burgersim.usage import TokenPrices, TokenUsage, UsageText


@dataclass(frozen=True)
class RunReport:
    run_id: str
    started_at: datetime
    elapsed_seconds: float
    panel: str
    provider: str
    helpdesk: bool
    knowledge: str
    letter: str
    purpose: str | None
    reactions: list[PersonaReaction]
    timings: list[StepTiming]
    usage: TokenUsage
    prices: TokenPrices | None


class ReportFonts:
    """Registers the Unicode TrueType fonts that ship with ReportLab.

    The PDF base fonts only cover Latin-1. Common symbols the font lacks get a
    plain-text stand-in; other characters it has no glyph for, mostly emoji in
    model output, are left out rather than printed as boxes or question marks.
    """

    DIRECTORY = Path(reportlab.__file__).parent / "fonts"
    REGULAR = "Vera"
    BOLD = "Vera-Bold"
    ITALIC = "Vera-Italic"
    BOLD_ITALIC = "Vera-BoldItalic"
    FILES = {REGULAR: "Vera.ttf", BOLD: "VeraBd.ttf", ITALIC: "VeraIt.ttf", BOLD_ITALIC: "VeraBI.ttf"}
    STAND_INS = {
        "→": "->", "←": "<-", "⇒": "=>", "↔": "<->",
        "✓": "v", "✔": "v", "✗": "x", "✘": "x",
        "≤": "<=", "≥": ">=", "≠": "!=",
    }

    def __init__(self):
        if self.REGULAR not in pdfmetrics.getRegisteredFontNames():
            for name, file in self.FILES.items():
                pdfmetrics.registerFont(TTFont(name, str(self.DIRECTORY / file)))
            pdfmetrics.registerFontFamily(
                self.REGULAR,
                normal=self.REGULAR,
                bold=self.BOLD,
                italic=self.ITALIC,
                boldItalic=self.BOLD_ITALIC,
            )
        self._glyphs = set(pdfmetrics.getFont(self.REGULAR).face.charToGlyph)

    def printable(self, text: str) -> str:
        return "".join(self._printable_character(character) for character in text)

    def _printable_character(self, character: str) -> str:
        if character in "\n\t" or ord(character) in self._glyphs:
            return character
        return self.STAND_INS.get(character, "")


class Markup:
    """Turns plain or lightly formatted model text into ReportLab paragraph markup."""

    _BOLD = re.compile(r"\*\*(.+?)\*\*")
    _ITALIC = re.compile(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])")

    def __init__(self, fonts: ReportFonts):
        self._fonts = fonts

    def inline(self, text: str) -> str:
        markup = escape(self._fonts.printable(text.strip()))
        markup = self._BOLD.sub(r"<b>\1</b>", markup)
        markup = self._ITALIC.sub(r"<i>\1</i>", markup)
        return markup.replace("\n", "<br/>")


class ReportStyles:
    INK = colors.HexColor("#1f2933")
    MUTED = colors.HexColor("#616e7c")
    RULE = colors.HexColor("#cbd2d9")
    HEADER_FILL = colors.HexColor("#e4e7eb")

    def __init__(self):
        base = ParagraphStyle(
            "base",
            fontName=ReportFonts.REGULAR,
            fontSize=9.5,
            leading=13,
            textColor=self.INK,
            alignment=TA_LEFT,
        )
        self.body = base
        self.title = ParagraphStyle("title", base, fontName=ReportFonts.BOLD, fontSize=20, leading=24, spaceAfter=4)
        self.h1 = ParagraphStyle("h1", base, fontName=ReportFonts.BOLD, fontSize=15, leading=19, spaceBefore=6, spaceAfter=6)
        self.h2 = ParagraphStyle("h2", base, fontName=ReportFonts.BOLD, fontSize=12, leading=15, spaceBefore=10, spaceAfter=4)
        self.h3 = ParagraphStyle("h3", base, fontName=ReportFonts.BOLD, fontSize=10, leading=13, spaceBefore=8, spaceAfter=2)
        self.caption = ParagraphStyle("caption", base, fontSize=8.5, leading=11, textColor=self.MUTED)
        self.quote = ParagraphStyle("quote", base, leftIndent=8 * mm, textColor=self.INK, fontName=ReportFonts.ITALIC)
        self.bullet = ParagraphStyle("bullet", base, leftIndent=6 * mm, bulletIndent=1.5 * mm)
        self.cell = ParagraphStyle("cell", base, fontSize=8, leading=10.5)
        self.cell_header = ParagraphStyle("cell_header", self.cell, fontName=ReportFonts.BOLD)
        self.thought = ParagraphStyle("thought", base, fontName=ReportFonts.ITALIC, textColor=self.MUTED, leftIndent=4 * mm)
        self.speaker = ParagraphStyle("speaker", base, fontName=ReportFonts.BOLD, spaceBefore=6)
        self.letter = ParagraphStyle("letter", base, fontSize=9, leading=12.5, spaceAfter=5)


class PdfReportWriter:
    """Lays out a RunReport as an A4 PDF in the order the app shows the results."""

    MARGIN = 18 * mm
    WIDTH = A4[0] - 2 * MARGIN

    def __init__(self):
        self._fonts = ReportFonts()
        self._markup = Markup(self._fonts)
        self._styles = ReportStyles()

    def write(self, report: RunReport) -> bytes:
        buffer = BytesIO()
        document = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            leftMargin=self.MARGIN,
            rightMargin=self.MARGIN,
            topMargin=self.MARGIN,
            bottomMargin=self.MARGIN,
            title=f"BurgerSim-rapport {report.run_id}",
            author="BurgerSim",
        )
        story = [
            *self._cover(report),
            *self._letter(report),
            PageBreak(),
            *self._findings(report.reactions),
        ]
        if report.helpdesk:
            story += [PageBreak(), *self._calls(report)]
        story += [PageBreak(), *self._transcripts(report.reactions)]
        story += [PageBreak(), *self._timings(report)]
        document.build(story, onFirstPage=self._footer(report), onLaterPages=self._footer(report))
        return buffer.getvalue()

    def _footer(self, report: RunReport):
        def draw(canvas, document):
            canvas.saveState()
            canvas.setFont(ReportFonts.REGULAR, 7.5)
            canvas.setFillColor(ReportStyles.MUTED)
            canvas.drawString(
                self.MARGIN,
                10 * mm,
                f"BurgerSim · run {report.run_id} · {report.started_at:%d-%m-%Y %H:%M} · "
                "gesimuleerde burgers, geen echte reacties",
            )
            canvas.drawRightString(A4[0] - self.MARGIN, 10 * mm, f"pagina {document.page}")
            canvas.restoreState()

        return draw

    def _cover(self, report: RunReport) -> list[Flowable]:
        minutes, seconds = divmod(round(report.elapsed_seconds), 60)
        rows = [
            ("Datum", f"{report.started_at:%d-%m-%Y %H:%M}"),
            ("Run", report.run_id),
            ("Panel", f"{report.panel} ({len(report.reactions)} burgers)"),
            ("Taalmodel", report.provider),
            ("Telefoongesprek", "aan" if report.helpdesk else "uit"),
            ("Kennisbank", report.knowledge if report.helpdesk else "niet gebruikt"),
            ("Doorlooptijd", f"{minutes} min {seconds} s"),
            ("Modelgebruik", UsageText(report.usage, report.prices).text()),
        ]
        return [
            Paragraph("BurgerSim-rapport", self._styles.title),
            Paragraph(
                "Hoe een panel van gesimuleerde burgers de brief las en begreep. "
                "De reacties komen van een taalmodel, niet van echte burgers.",
                self._styles.caption,
            ),
            Spacer(0, 6 * mm),
            self._table(
                [[self._cell(label, header=True), self._cell(value)] for label, value in rows],
                [35 * mm, self.WIDTH - 35 * mm],
                header=False,
            ),
        ]

    def _letter(self, report: RunReport) -> list[Flowable]:
        story: list[Flowable] = [Paragraph("De brief", self._styles.h1)]
        if report.purpose:
            story += [
                Paragraph("Doel van de brief", self._styles.h3),
                Paragraph(self._markup.inline(report.purpose), self._styles.body),
                Spacer(0, 3 * mm),
            ]
        story.append(Paragraph("Tekst", self._styles.h3))
        for block in re.split(r"\n\s*\n", report.letter.strip()):
            story.append(self._letter_block(block))
        return story

    def _letter_block(self, block: str) -> Paragraph:
        heading = re.match(r"^(#{1,6})\s+(.*)", block.strip())
        if heading:
            return Paragraph(self._markup.inline(heading.group(2)), self._styles.h3)
        return Paragraph(self._markup.inline(block), self._styles.letter)

    def _findings(self, reactions: list[PersonaReaction]) -> list[Flowable]:
        with_purpose = any(r.findings.purpose_understood is not None for r in reactions)
        header = ["Burger", "Ernst", "Begrepen actie", "Begrepen termijn", "Toon"]
        widths = [34, 16, 48, 34, 40]
        if with_purpose:
            header.append("Doel begrepen")
            widths = [34, 14, 40, 28, 30, 26]
        rows = [[self._cell(text, header=True) for text in header]]
        for reaction in reactions:
            findings = reaction.findings
            row = [
                reaction.name,
                findings.severity,
                findings.understood_action,
                findings.understood_deadline,
                findings.tone,
            ]
            if with_purpose:
                row.append(findings.purpose_understood or "")
            rows.append([self._cell(text) for text in row])
        return [
            Paragraph("Bevindingen over de brief", self._styles.h1),
            Paragraph(
                "Afgeleid uit hoe elke burger de brief las. Alleen problemen waar een "
                "burger zelf tegenaan liep.",
                self._styles.caption,
            ),
            Spacer(0, 3 * mm),
            self._table(rows, self._widths(widths)),
            *self._grouped(
                "Onduidelijke passages",
                {r.name: r.findings.unclear_passages for r in reactions},
                "Geen burger liep vast op een passage.",
                self._styles.quote,
            ),
            *self._grouped(
                "Ontbrekende informatie",
                {r.name: r.findings.missing_information for r in reactions},
                "Geen burger miste informatie.",
                self._styles.bullet,
            ),
        ]

    def _grouped(
        self, title: str, items_by_name: dict[str, list[str]], empty: str, style: ParagraphStyle
    ) -> list[Flowable]:
        grouped = FindingGroups.by_item(items_by_name)
        story: list[Flowable] = [Paragraph(title, self._styles.h2)]
        if not grouped:
            story.append(Paragraph(empty, self._styles.caption))
        for item, names in grouped.items():
            bullet = "•" if style is self._styles.bullet else None
            story.append(
                KeepTogether(
                    [
                        Paragraph(self._markup.inline(item), style, bulletText=bullet),
                        Paragraph(
                            self._markup.inline(f"Genoemd door {', '.join(names)}"),
                            ParagraphStyle("named", self._styles.caption, leftIndent=style.leftIndent, spaceAfter=4),
                        ),
                    ]
                )
            )
        return story

    def _calls(self, report: RunReport) -> list[Flowable]:
        calls = {r.name: r.call for r in report.reactions if r.call is not None}
        story: list[Flowable] = [Paragraph("Telefoongesprek met de gemeente", self._styles.h1)]
        if not calls:
            return story + [
                Paragraph(
                    "Er waren geen gesprekken: er waren geen bronbestanden of codebase "
                    "om uit te antwoorden.",
                    self._styles.caption,
                )
            ]
        story += [
            Paragraph(
                self._markup.inline(
                    "Na het lezen belde elke burger het Klantcontactcentrum. De medewerker "
                    f"antwoordt alleen uit de kennisbank: {report.knowledge}."
                ),
                self._styles.caption,
            ),
            Paragraph("Vragen aan de gemeente", self._styles.h2),
        ]
        rows = [
            [self._cell(text, header=True) for text in ("Burger", "Vraag", "Oorzaak", "Beantwoord", "Antwoord van de gemeente")]
        ]
        for name, call in calls.items():
            for question in call.findings.questions:
                rows.append(
                    [
                        self._cell(text)
                        for text in (name, question.question, question.cause, question.answered, question.answer)
                    ]
                )
        if len(rows) == 1:
            story.append(Paragraph("Geen burger stelde een vraag.", self._styles.caption))
        else:
            story.append(self._table(rows, self._widths([34, 38, 27, 26, 49])))
        for name, call in calls.items():
            story += self._call(name, call)
        return story

    def _call(self, name: str, call: HelpdeskCall) -> list[Flowable]:
        story: list[Flowable] = [
            Paragraph(self._markup.inline(f"Gesprek met {name}"), self._styles.h2),
            Paragraph(
                "<b>Na het gesprek weet de burger wat te doen:</b> "
                + self._markup.inline(call.findings.resolved),
                self._styles.body,
            ),
        ]
        if not call.turns:
            story.append(Paragraph("De burger had geen vragen en belde niet.", self._styles.caption))
        for turn in call.turns:
            story += [
                Paragraph(self._markup.inline(turn.speaker), self._styles.speaker),
                Paragraph(self._markup.inline(turn.text), self._styles.body),
            ]
        return story

    def _transcripts(self, reactions: list[PersonaReaction]) -> list[Flowable]:
        story: list[Flowable] = [Paragraph("Leesonderzoek per burger", self._styles.h1)]
        for reaction in reactions:
            story.append(Paragraph(self._markup.inline(reaction.name), self._styles.h2))
            for answer in reaction.answers:
                story.append(Paragraph(self._markup.inline(answer.question.title), self._styles.h3))
                for statement in answer.statements:
                    story.append(Paragraph(self._markup.inline(statement), self._styles.body))
                if not answer.statements:
                    story.append(Paragraph(self._markup.inline(f"{reaction.name} heeft niets gezegd."), self._styles.caption))
                for thought in answer.thoughts:
                    story.append(Paragraph("Gedachte: " + self._markup.inline(thought), self._styles.thought))
        return story

    def _timings(self, report: RunReport) -> list[Flowable]:
        rows = [[self._cell(text, header=True) for text in ("Wie", "Stap", "Duur")]]
        for timing in report.timings:
            rows.append(
                [self._cell(timing.subject), self._cell(timing.step), self._cell(f"{timing.seconds:.1f} s")]
            )
        return [
            Paragraph("Doorlooptijd", self._styles.h1),
            Paragraph(
                "Burgers lezen tegelijk, dus de stappen tellen niet op tot de doorlooptijd.",
                self._styles.caption,
            ),
            Spacer(0, 3 * mm),
            self._table(rows, self._widths([50, 80, 30])),
        ]

    def _cell(self, text: str, header: bool = False) -> Paragraph:
        style = self._styles.cell_header if header else self._styles.cell
        return Paragraph(self._markup.inline(text), style)

    def _widths(self, parts: list[float]) -> list[float]:
        total = sum(parts)
        return [self.WIDTH * part / total for part in parts]

    def _table(self, rows: list[list[Paragraph]], widths: list[float], header: bool = True) -> Table:
        table = Table(rows, colWidths=widths, repeatRows=1 if header else 0)
        style = [
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("GRID", (0, 0), (-1, -1), 0.4, ReportStyles.RULE),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ]
        if header:
            style.append(("BACKGROUND", (0, 0), (-1, 0), ReportStyles.HEADER_FILL))
        else:
            style.append(("BACKGROUND", (0, 0), (0, -1), ReportStyles.HEADER_FILL))
        table.setStyle(TableStyle(style))
        return table


class ReportArchive:
    DIRECTORY = Path(__file__).resolve().parents[2] / "reports"

    def save(self, report: RunReport, pdf: bytes) -> Path:
        self.DIRECTORY.mkdir(exist_ok=True)
        path = self.DIRECTORY / f"burgersim-{report.started_at:%Y%m%d-%H%M%S}-{report.run_id}.pdf"
        path.write_bytes(pdf)
        return path

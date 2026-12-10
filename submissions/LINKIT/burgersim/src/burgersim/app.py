import re
import time
from dataclasses import dataclass
from functools import partial
from pathlib import Path

import pandas
import streamlit as st

from burgersim.example import ExampleInput
from burgersim.helpdesk import HelpdeskCall
from burgersim.hillclimb import (
    ClimbCost,
    ClimbProgress,
    ClimbResult,
    ClimbSettings,
    FactCheckLabel,
    HillClimber,
    HoldoutResult,
    LetterVersion,
    Metrics,
)
from burgersim.knowledge import (
    KnowledgeBase,
    KnowledgeBaseBuilder,
    KnowledgeBaseError,
    SourceFile,
)
from burgersim.panels import Panel, Panels
from burgersim.parallel import DaemonThreadPool
from burgersim.providers import Provider, Providers
from burgersim.report import PdfReportWriter, ReportArchive, RunReport
from burgersim.runlog import ActiveStep, RunLog, RunTimings, StepTiming, logger
from burgersim.troupe import FindingGroups, PersonaReaction, ReadingAnswer, Troupe
from burgersim.usage import TokenPrices, UsageText, UsageWindow


@dataclass(frozen=True)
class CodebaseUrl:
    PATTERN = r"^(https://[^\s/]+/\S+|git@[^\s:]+:\S+)$"
    HINT = "Gebruik een HTTPS- of SSH-git-URL, zoals https://github.com/org/repo.git."

    value: str

    def is_valid(self) -> bool:
        return re.fullmatch(self.PATTERN, self.value) is not None


@dataclass(frozen=True)
class TroupeRequest:
    letter: str
    purpose: str | None
    sources: list[SourceFile]
    codebase: CodebaseUrl | None
    provider: Provider | None
    panel: Panel
    helpdesk: bool


@dataclass(frozen=True)
class ClimbOptions:
    rounds: int
    candidates: int
    alpha: float
    holdout: Panel
    fact_check: bool


class BurgerSimApp:
    SOURCE_FILE_TYPES = ["pdf", "docx", "txt", "md"]
    REACTIONS_KEY = "reactions"
    REACTIONS_PROVIDER_KEY = "reactions_provider"
    REACTIONS_PANEL_KEY = "reactions_panel"
    REACTIONS_KNOWLEDGE_KEY = "reactions_knowledge"
    REACTIONS_HELPDESK_KEY = "reactions_helpdesk"
    REACTIONS_USAGE_KEY = "reactions_usage"
    REPORT_KEY = "report"
    CLIMB_KEY = "climb"
    LATEST_RESULT_KEY = "latest_result"
    LETTER_KEY = "letter"
    FINDINGS_TAB = "Bevindingen"
    CLIMB_TAB = "Verbeteren"
    # Part of the name the panel factory gives a hold-out panel.
    HOLDOUT_MARK = "hold-out"
    ALPHAS = (0.01, 0.05, 0.10)

    def render(self):
        RunLog.install()
        st.set_page_config(page_title="BurgerSim", page_icon="✉️", layout="wide")
        st.session_state.setdefault(self.REACTIONS_KEY, [])
        st.session_state.setdefault(self.REACTIONS_PROVIDER_KEY, None)
        st.session_state.setdefault(self.REACTIONS_PANEL_KEY, None)
        st.session_state.setdefault(self.REACTIONS_KNOWLEDGE_KEY, None)
        st.session_state.setdefault(self.REACTIONS_HELPDESK_KEY, False)
        st.session_state.setdefault(self.REACTIONS_USAGE_KEY, "")
        st.session_state.setdefault(self.REPORT_KEY, None)
        st.session_state.setdefault(self.CLIMB_KEY, None)
        st.session_state.setdefault(self.LATEST_RESULT_KEY, self.FINDINGS_TAB)

        st.title("BurgerSim")
        st.caption("Test een brief aan burgers op een groep gesimuleerde burgers.")

        # A form commits every input on submit, so a letter that was just pasted
        # counts without first clicking outside the text area.
        with st.form("troupe_input", border=False):
            sources_column, letter_column = st.columns([1, 2], gap="large")
            with sources_column:
                panel = self._render_panel_choice()
                helpdesk = self._render_helpdesk_choice()
                sources = self._render_source_upload()
                codebase = self._render_codebase_input()
                provider = self._render_provider_choice()
            with letter_column:
                letter = self._render_letter_input()
                purpose = self._render_purpose_input()
                climb_options = self._render_climb_options()

            with st.container(horizontal=True):
                submitted = st.form_submit_button(
                    "Activeer troupe",
                    key="activate_troupe",
                    type="primary",
                    icon=":material/groups:",
                )
                climb_submitted = st.form_submit_button(
                    "Verbeter brief",
                    key="improve_letter",
                    icon=":material/trending_up:",
                    help=(
                        "Herschrijft de brief in rondes en houdt een versie alleen als "
                        "het panel die aantoonbaar beter leest. Duurt lang: zie de "
                        "instellingen voor verbeteren."
                    ),
                )

        request = TroupeRequest(
            letter=letter,
            purpose=purpose,
            sources=sources,
            codebase=codebase,
            provider=provider,
            panel=panel,
            helpdesk=helpdesk,
        )
        if submitted:
            self._submit(request)
        if climb_submitted:
            self._submit_climb(request, climb_options)

        self._render_results()

    def _submit(self, request: TroupeRequest):
        if not request.letter.strip():
            st.warning("Plak eerst een brief.", title="Geen brief")
            return
        if request.codebase is not None and not request.codebase.is_valid():
            st.error(CodebaseUrl.HINT, title="Ongeldige codebase-URL")
            return
        if request.provider is None:
            st.warning("Kies een taalmodel voor de troupe.", title="Geen taalmodel")
            return
        self._activate_troupe(request, request.provider)

    def _submit_climb(self, request: TroupeRequest, options: ClimbOptions):
        if not request.letter.strip():
            st.warning("Plak eerst een brief.", title="Geen brief")
            return
        if request.provider is None:
            st.warning("Kies een taalmodel voor de troupe.", title="Geen taalmodel")
            return
        if request.purpose is None:
            st.warning(
                "Vul het doel van de brief in. Daarmee meet het panel of een "
                "herschrijving beter is.",
                title="Geen doel van de brief",
            )
            return
        self._start_climb(request, request.provider, request.purpose, options)

    def _render_climb_options(self) -> ClimbOptions:
        panels = {panel.name: panel for panel in Panels.load_all()}
        names = list(panels)
        holdout_index = next(
            (
                index
                for index, name in enumerate(names)
                if self.HOLDOUT_MARK in name.lower()
            ),
            len(names) - 1,
        )
        with st.expander("Instellingen voor verbeteren", icon=":material/tune:"):
            st.caption(
                "Verbeteren laat het panel elke herschrijving lezen. Reken per ronde "
                "op het aantal kandidaten keer de leestijd van het hele panel. Kies "
                "als panel een groot selectiepanel: met een handvol burgers is een "
                "verbetering statistisch niet aan te tonen. Geüploade bronbestanden "
                "worden gebruikt om ontbrekende informatie aan te vullen."
            )
            rounds_column, candidates_column = st.columns(2)
            rounds = rounds_column.number_input(
                "Rondes", min_value=1, max_value=8, value=4, key="climb_rounds"
            )
            candidates = candidates_column.number_input(
                "Herschrijvingen per ronde",
                min_value=1,
                max_value=4,
                value=1,
                key="climb_candidates",
            )
            alpha = st.segmented_control(
                "Significantieniveau (alpha)",
                options=self.ALPHAS,
                default=0.05,
                format_func=lambda option: f"{option:.2f}".replace(".", ","),
                key="climb_alpha",
                help=(
                    "De kans op een vals alarm over alle vergelijkingen samen. Wordt "
                    "gedeeld door het aantal kandidaten keer het aantal maten."
                ),
            )
            holdout = st.selectbox(
                "Hold-outpanel voor de eindtoets",
                options=names,
                index=holdout_index,
                format_func=lambda option: panels[option].label,
                key="climb_holdout",
                help=(
                    "Andere burgers dan het panel hierboven lezen aan het eind de "
                    "oorspronkelijke en de beste brief. Alleen die vergelijking laat "
                    "zien of de verbetering echt is."
                ),
            )
            fact_check = st.checkbox(
                "Feiten controleren",
                value=False,
                key="climb_fact_check",
                help=(
                    "Keurt een herschrijving af die een feit uit de brief kwijtraakt "
                    "of een feit toevoegt dat in de brief noch in een bron staat. "
                    "Staat uit zolang het om het principe van verbeteren gaat."
                ),
            )
        return ClimbOptions(
            rounds=int(rounds),
            candidates=int(candidates),
            alpha=alpha if alpha is not None else 0.05,
            holdout=panels[holdout],
            fact_check=fact_check,
        )

    def _render_panel_choice(self) -> Panel:
        st.subheader("Panel")
        panels = {panel.name: panel for panel in Panels.load_all()}
        name = st.selectbox(
            "Groep burgers die de brief leest",
            options=list(panels),
            format_func=lambda option: panels[option].label,
            key="panel",
        )
        return panels[name]

    def _render_helpdesk_choice(self) -> bool:
        return st.checkbox(
            "Burgers bellen na het lezen de gemeente",
            value=True,
            key="helpdesk",
            help=(
                "Een medewerker van het Klantcontactcentrum beantwoordt hun vragen uit "
                "de bronbestanden en de codebase. Uitzetten maakt een run veel sneller; "
                "bronnen en codebase worden dan niet gelezen."
            ),
        )

    def _render_source_upload(self) -> list[SourceFile]:
        st.subheader("Bronbestanden")
        uploads = st.file_uploader(
            "Achtergrondmateriaal, zoals beleidsstukken, regelgeving of veelgestelde vragen",
            type=self.SOURCE_FILE_TYPES,
            accept_multiple_files=True,
        )
        return [SourceFile(name=upload.name, content=upload.getvalue()) for upload in uploads]

    def _render_codebase_input(self) -> CodebaseUrl | None:
        st.subheader("Codebase")
        url = st.text_input(
            "Git-URL van de relevante overheidscodebase (optioneel)",
            key="codebase_url",
            placeholder="https://github.com/org/repo.git",
            icon=":material/code:",
            validate=(CodebaseUrl.PATTERN, CodebaseUrl.HINT),
        ).strip()
        return CodebaseUrl(url) if url else None

    def _render_provider_choice(self) -> Provider | None:
        st.subheader("Taalmodel")
        configured = Providers.configured()
        unavailable = [p.label for p in Providers.ALL if p not in configured]
        if not configured:
            st.error(
                "Zet een API-sleutel in mise.local.toml en herstart de app.",
                title="Geen taalmodel beschikbaar",
            )
            return None
        key = st.segmented_control(
            "Taalmodel waarmee de troupe leest",
            options=[provider.key for provider in configured],
            format_func=lambda option: Providers.by_key(option).label,
            default=configured[0].key,
            key="provider",
        )
        if unavailable:
            st.caption(f"Geen API-sleutel voor: {', '.join(unavailable)}.")
        return Providers.by_key(key) if key else None

    def _render_letter_input(self) -> str:
        st.subheader("Voorgestelde brief")
        return st.text_area(
            "Plak hier de brief die je naar de burger wilt sturen",
            value=ExampleInput.letter(),
            key=BurgerSimApp.LETTER_KEY,
            required=True,
            height=400,
            placeholder="Beste heer/mevrouw, ...",
        )

    def _render_purpose_input(self) -> str | None:
        purpose = st.text_area(
            "Doel van de brief (optioneel): wat moet de burger begrijpen of doen, "
            "en vóór wanneer?",
            value=ExampleInput.PURPOSE,
            key="purpose",
            height=100,
            placeholder="De burger dient vóór 1 maart bezwaar in via het formulier op de website.",
            help="Hiermee controleert de troupe of burgers de bedoeling van de brief oppikken.",
        ).strip()
        return purpose or None

    def _activate_troupe(self, request: TroupeRequest, provider: Provider):
        timings = RunTimings(RunLog.new_run_id())
        logger.info(
            "[%s] Run gestart: panel %s (%d burgers), %s, telefoongesprek %s, "
            "%d bronbestand(en), codebase %s",
            timings.run_id,
            request.panel.name,
            len(request.panel.personas),
            provider.label,
            "aan" if request.helpdesk else "uit",
            len(request.sources),
            request.codebase.value if request.codebase is not None else "geen",
        )
        with st.status("Run voorbereiden...", expanded=False) as status:
            if request.helpdesk:
                status.update(label="Bronnen voor de gemeente verzamelen...")
                try:
                    with timings.measure("gemeente", "bronnen verzamelen"):
                        knowledge = KnowledgeBaseBuilder().build(
                            request.sources,
                            request.codebase.value if request.codebase is not None else None,
                        )
                except KnowledgeBaseError as error:
                    logger.error("[%s] Bronnen niet gelezen: %s", timings.run_id, error)
                    status.update(label="Bronnen konden niet worden gelezen.", state="error")
                    st.error(str(error), title="Bronnen niet gelezen")
                    return
                logger.info("[%s] Kennisbank: %s", timings.run_id, knowledge.describe())
            else:
                # An empty knowledge base means: no calls.
                knowledge = KnowledgeBase.empty()
            status.update(
                label=f"Panel {request.panel.name} leest de brief met {provider.label}...",
                expanded=True,
            )
            usage = UsageWindow()
            progress = RunProgressView(
                timings, request.panel, not knowledge.is_empty(), usage, provider.prices
            )
            # On a worker thread, so this script thread is free to redraw the progress.
            pool = DaemonThreadPool(max_workers=1, thread_name_prefix="troupe")
            try:
                [reactions] = pool.run(
                    [
                        partial(
                            Troupe(timings).activate,
                            request.letter,
                            request.purpose,
                            provider,
                            request.panel,
                            knowledge,
                        )
                    ],
                    on_tick=progress.render,
                )
            except Exception:
                logger.exception("[%s] Run mislukt na %.1f s", timings.run_id, timings.elapsed())
                raise
            finally:
                timings.log_summary()
            progress.render()
            cost = UsageText(usage.so_far(), provider.prices)
            logger.info("[%s] Modelgebruik: %s", timings.run_id, cost.text())
            status.update(
                label=(
                    "De troupe heeft de brief gelezen in "
                    f"{Duration(timings.elapsed()).text()} · {cost.euros()}."
                ),
                state="complete",
                expanded=False,
            )
        st.session_state[self.REACTIONS_KEY] = reactions
        st.session_state[self.REACTIONS_PROVIDER_KEY] = provider.label
        st.session_state[self.REACTIONS_PANEL_KEY] = request.panel.name
        st.session_state[self.REACTIONS_KNOWLEDGE_KEY] = knowledge.describe()
        st.session_state[self.REACTIONS_HELPDESK_KEY] = request.helpdesk
        st.session_state[self.REACTIONS_USAGE_KEY] = cost.text()
        st.session_state[self.REPORT_KEY] = None
        st.session_state[self.LATEST_RESULT_KEY] = self.FINDINGS_TAB
        report = RunReport(
            run_id=timings.run_id,
            started_at=timings.started_at,
            elapsed_seconds=timings.elapsed(),
            panel=request.panel.name,
            provider=provider.label,
            helpdesk=request.helpdesk,
            knowledge=knowledge.describe(),
            letter=request.letter,
            purpose=request.purpose,
            reactions=reactions,
            timings=timings.steps(),
            usage=cost.usage,
            prices=provider.prices,
        )
        path = ReportArchive().save(report, PdfReportWriter().write(report))
        logger.info("[%s] Rapport opgeslagen: %s", timings.run_id, path)
        st.session_state[self.REPORT_KEY] = path

    def _start_climb(
        self, request: TroupeRequest, provider: Provider, purpose: str, options: ClimbOptions
    ):
        with st.status("Verbeteren voorbereiden...", expanded=True) as status:
            try:
                # Sources fill in missing information, also when nobody calls the helpdesk.
                knowledge = KnowledgeBaseBuilder().build(request.sources, None)
            except KnowledgeBaseError as error:
                logger.error("Bronnen niet gelezen: %s", error)
                status.update(label="Bronnen konden niet worden gelezen.", state="error")
                st.error(str(error), title="Bronnen niet gelezen")
                return
            settings = ClimbSettings(
                letter=request.letter,
                purpose=purpose,
                panel=request.panel,
                holdout=options.holdout,
                provider=provider,
                knowledge=knowledge,
                rounds=options.rounds,
                candidates=options.candidates,
                alpha=options.alpha,
                fact_check=options.fact_check,
            )
            st.caption(ClimbCost(settings).text())
            status.update(
                label=f"Panel {request.panel.name} verbetert de brief met {provider.label}..."
            )
            progress = ClimbProgress(settings.rounds)
            view = ClimbProgressView(progress, UsageWindow(), provider.prices)
            # On a worker thread, so this script thread is free to redraw the progress.
            pool = DaemonThreadPool(max_workers=1, thread_name_prefix="climb")
            try:
                [result] = pool.run([HillClimber(settings, progress).run], on_tick=view.render)
            except Exception:
                logger.exception("Verbeteren mislukt; wat er al was staat in de map climbs.")
                raise
            view.render()
            status.update(
                label=(
                    f"Verbeteren klaar in {Duration(result.elapsed_seconds).text()} · "
                    f"{UsageText(result.usage, provider.prices).euros()}."
                ),
                state="complete",
                expanded=False,
            )
        st.session_state[self.CLIMB_KEY] = result
        st.session_state[self.LATEST_RESULT_KEY] = self.CLIMB_TAB

    def _render_results(self):
        reactions = st.session_state[self.REACTIONS_KEY]
        climb = st.session_state[self.CLIMB_KEY]
        if climb is None:
            self._render_reactions(reactions)
            return
        if not reactions:
            ClimbResultView(climb).render()
            return
        findings_tab, climb_tab = st.tabs(
            [self.FINDINGS_TAB, self.CLIMB_TAB],
            default=st.session_state[self.LATEST_RESULT_KEY],
        )
        with findings_tab:
            self._render_reactions(reactions)
        with climb_tab:
            ClimbResultView(climb).render()

    def _render_reactions(self, reactions: list[PersonaReaction]):
        if not reactions:
            return
        self._render_report_download(st.session_state[self.REPORT_KEY])
        FindingsView(reactions).render()
        st.caption(
            f"Gelezen door panel {st.session_state[self.REACTIONS_PANEL_KEY]} "
            f"met {st.session_state[self.REACTIONS_PROVIDER_KEY]} · "
            f"{st.session_state[self.REACTIONS_USAGE_KEY]}."
        )
        if st.session_state[self.REACTIONS_HELPDESK_KEY]:
            CallView(reactions, st.session_state[self.REACTIONS_KNOWLEDGE_KEY]).render()
        TranscriptView(reactions).render()

    def _render_report_download(self, path: Path | None):
        if path is None:
            return
        st.download_button(
            "Download rapport (pdf)",
            data=path.read_bytes(),
            file_name=path.name,
            mime="application/pdf",
            icon=":material/picture_as_pdf:",
            key="download_report",
        )
        st.caption(f"Ook opgeslagen als {path}")


@dataclass(frozen=True)
class Duration:
    seconds: float

    def text(self) -> str:
        minutes, seconds = divmod(round(self.seconds), 60)
        return f"{minutes} min {seconds} s" if minutes else f"{seconds} s"


class PanelProgress:
    """Draws per citizen which phase of a panel's reading is going on.

    Reads the steps RunTimings measures; called from the script thread while
    the citizens run on worker threads.
    """

    def __init__(self, timings: RunTimings, panel: Panel, with_call: bool):
        self._timings = timings
        self._names = [persona.name for persona in panel.personas]
        self._phases = Troupe.phases(with_call)

    def draw(self, only_busy: bool = False):
        """With only_busy, a large panel shows just the citizens reading right now."""
        finished = self._timings.steps()
        active = {step.subject: step for step in self._timings.active_steps()}
        total = len(self._names) * len(self._phases)
        done = sum(1 for step in finished if step.step in self._phases)
        st.progress(
            done / total,
            text=(
                f"{done} van {total} stappen klaar · "
                f"{Duration(self._timings.elapsed()).text()}"
            ),
        )
        names = [name for name in self._names if name in active] if only_busy else self._names
        lines = [self._line(name, finished, active.get(name)) for name in names]
        helpdesk = active.get(Troupe.HELPDESK_SUBJECT)
        if helpdesk is not None:
            lines.insert(
                0,
                f":material/hourglass_top: **Gemeente** · {helpdesk.step} · "
                f"{Duration(helpdesk.seconds()).text()}",
            )
        st.markdown("  \n".join(lines))

    def _line(self, name: str, finished: list[StepTiming], active: ActiveStep | None) -> str:
        own = [step for step in finished if step.subject == name]
        if len(own) == len(self._phases):
            total = sum(step.seconds for step in own)
            return f":material/check_circle: **{name}** · klaar · {Duration(total).text()}"
        if active is not None:
            icon = ":material/call:" if active.step == Troupe.CALL else ":material/hourglass_top:"
            position = self._phases.index(active.step) + 1
            return (
                f"{icon} **{name}** · {active.step} ({position}/{len(self._phases)}) · "
                f"{Duration(active.seconds()).text()}"
            )
        if own:
            return f":material/hourglass_top: **{name}** · bezig"
        return f":material/schedule: **{name}** · wacht op een vrije plek"


class CostLine:
    """The model usage and cost of a running run, so far."""

    def __init__(self, usage: UsageWindow, prices: TokenPrices | None):
        self._usage = usage
        self._prices = prices

    def draw(self):
        st.caption(
            f":material/euro: Tot nu toe: {UsageText(self._usage.so_far(), self._prices).text()}"
        )


class RunProgressView:
    """Shows the progress of one run of the troupe, redrawn in place."""

    def __init__(
        self,
        timings: RunTimings,
        panel: Panel,
        with_call: bool,
        usage: UsageWindow,
        prices: TokenPrices | None,
    ):
        self._progress = PanelProgress(timings, panel, with_call)
        self._cost = CostLine(usage, prices)
        self._placeholder = st.empty()

    def render(self):
        with self._placeholder.container():
            self._cost.draw()
            self._progress.draw()


class ClimbProgressView:
    """Shows where a climb is and, while a panel reads, who is reading; redrawn in place."""

    def __init__(
        self, progress: ClimbProgress, usage: UsageWindow, prices: TokenPrices | None
    ):
        self._progress = progress
        self._cost = CostLine(usage, prices)
        self._started = time.monotonic()
        self._placeholder = st.empty()

    def render(self):
        snapshot = self._progress.snapshot()
        stage = (
            f"Ronde {snapshot.round} van {snapshot.rounds}" if snapshot.round else "Nulmeting"
        )
        with self._placeholder.container():
            st.markdown(
                f"**{stage}** · {snapshot.phase} · {snapshot.versions_read} keer door "
                f"een panel gelezen · {Duration(time.monotonic() - self._started).text()}"
            )
            self._cost.draw()
            if snapshot.timings is not None and snapshot.panel is not None:
                PanelProgress(snapshot.timings, snapshot.panel, with_call=False).draw(
                    only_busy=True
                )


class ClimbResultView:
    """Shows what a climb found: the best letter, the evidence for it and every version."""

    def __init__(self, result: ClimbResult):
        self._result = result

    def render(self):
        result = self._result
        settings = result.settings
        st.header("Verbeterde brief")
        st.caption(
            f"Selectiepanel {settings.panel.label} · hold-outpanel {settings.holdout.label} · "
            f"{settings.provider.label} · {Duration(result.elapsed_seconds).text()} · "
            f"{UsageText(result.usage, settings.provider.prices).text()} · "
            f"alles staat in {result.folder}"
        )
        self._render_outcome()
        self._render_trajectory()
        if result.holdout is not None:
            self._render_best_letter()
            self._render_holdout(result.holdout)
        self._render_versions()
        if result.required_facts:
            with st.expander("Feiten die elke herschrijving moest behouden"):
                st.markdown("\n".join(f"- {fact}" for fact in result.required_facts))

    def _render_outcome(self):
        result = self._result
        if result.holdout is None:
            st.info(
                f"Geen van de {len(result.versions)} herschrijvingen las het "
                "selectiepanel significant beter dan de oorspronkelijke brief.",
                title="De oorspronkelijke brief blijft de beste",
            )
            return
        improved = result.holdout.improved()
        worsened = result.holdout.worsened()
        if worsened:
            st.warning(
                f"{result.best.label} won op het selectiepanel, maar het hold-outpanel "
                f"las die versie significant slechter op: {', '.join(worsened).lower()}.",
                title="Verbetering niet bevestigd",
            )
        elif improved:
            st.success(
                f"{result.best.label} is ook voor het hold-outpanel significant beter "
                f"op: {', '.join(improved).lower()}.",
                title="Verbetering bevestigd",
            )
        else:
            st.warning(
                f"{result.best.label} won op het selectiepanel, maar het hold-outpanel "
                "bevestigt de verbetering niet. De winst kan toeval zijn.",
                title="Verbetering niet bevestigd",
            )
        if not result.settings.independent_holdout:
            st.warning(
                "Het hold-outpanel deelt burgers met het selectiepanel. De eindtoets "
                "is daardoor geen onafhankelijke bevestiging.",
                title="Eindtoets niet onafhankelijk",
            )

    def _render_trajectory(self):
        trajectory = self._result.trajectory
        frame = pandas.DataFrame(
            [
                {"Ronde": str(score.round)}
                | {metric.label: round(score.means[metric.key], 2) for metric in Metrics.ALL}
                for score in trajectory
            ]
        )
        first, last = trajectory[0].means, trajectory[-1].means
        changes = ", ".join(
            f"{metric.label.lower()} van {self._number(first[metric.key])} naar "
            f"{self._number(last[metric.key])}"
            for metric in Metrics.ALL
        )
        st.subheader("Score van de beste brief per ronde")
        st.echarts_chart(
            {
                "legend": {"top": 0},
                "tooltip": {"trigger": "axis"},
                "grid": {"top": 48, "bottom": 48},
                "dataset": {"source": frame},
                "xAxis": {
                    "type": "category",
                    "name": "Ronde",
                    "nameLocation": "middle",
                    "nameGap": 28,
                },
                "yAxis": {"type": "value", "name": "Gemiddelde per burger"},
                "series": [{"type": "line"} for _ in Metrics.ALL],
            },
            alt=(
                "Gemiddelde score van de beste brief op het selectiepanel, van de "
                f"nulmeting tot ronde {trajectory[-1].round}: {changes}"
            ),
        )
        scales = "; ".join(f"{metric.label.lower()}: {metric.scale}" for metric in Metrics.ALL)
        st.caption(
            "Gemiddelde per burger op het selectiepanel; lager is beter. Ronde 0 is de "
            f"oorspronkelijke brief. Schalen: {scales}."
        )

    def _render_best_letter(self):
        best = self._result.best
        st.subheader(f"Beste brief: {best.label.lower()}")
        st.caption(f"Nadruk van deze herschrijving: {best.focus}.")
        with st.container(border=True):
            st.markdown(best.letter)
        with st.container(horizontal=True):
            st.button(
                "Gebruik deze brief",
                key="use_best_letter",
                icon=":material/edit_note:",
                on_click=self._use_letter,
                args=(best.letter,),
                help="Zet deze brief in het invoerveld, om hem verder te testen.",
            )
            st.download_button(
                "Download brief (md)",
                data=best.letter,
                file_name=f"brief-{self._result.run_id}.md",
                mime="text/markdown",
                icon=":material/download:",
                key="download_best_letter",
            )
        added = best.fact_check.from_sources if best.fact_check is not None else []
        if not self._result.settings.fact_check:
            st.warning(
                "De feitencontrole stond uit. Deze herschrijving kan feiten zijn "
                "kwijtgeraakt of hebben toegevoegd. Controleer de brief voordat u hem "
                "gebruikt.",
                title="Feiten niet gecontroleerd",
            )
        if added:
            st.warning(
                "\n".join(f"- {fact.fact} (bron: {fact.source})" for fact in added),
                title="Controleer deze feiten: ze komen uit de bronnen, niet uit de brief",
            )
        with st.expander("Verschil met de oorspronkelijke brief"):
            st.code(self._result.diff(), language="diff", wrap_lines=True)

    @staticmethod
    def _use_letter(letter: str):
        st.session_state[BurgerSimApp.LETTER_KEY] = letter

    def _render_holdout(self, holdout: HoldoutResult):
        st.subheader("Eindtoets op het hold-outpanel")
        st.dataframe(
            [
                {
                    "Maat": Metrics.label(comparison.metric),
                    "Oorspronkelijke brief": comparison.control_mean,
                    "Beste brief": comparison.treatment_mean,
                    "p-waarde": comparison.p_value,
                    "Effect": comparison.effect,
                    "Uitkomst": comparison.verdict,
                }
                for comparison in holdout.comparisons
            ],
            hide_index=True,
            column_config={
                "Oorspronkelijke brief": st.column_config.NumberColumn(format="%.2f"),
                "Beste brief": st.column_config.NumberColumn(format="%.2f"),
                "p-waarde": st.column_config.NumberColumn(format="%.4f"),
                "Effect": st.column_config.NumberColumn(
                    format="%.2f",
                    help=(
                        "Aandeel paren van lezers waarin de beste brief beter scoort; "
                        "0,50 betekent geen verschil."
                    ),
                ),
            },
            alt=(
                "Per maat het gemiddelde van de oorspronkelijke en de beste brief op het "
                "hold-outpanel, met p-waarde, effect en uitkomst. Significant beter op: "
                f"{', '.join(holdout.improved()).lower() or 'geen enkele maat'}"
            ),
        )
        st.caption(
            f"{len(holdout.best.scores)} andere burgers lazen beide brieven. Getoetst met "
            "Mann-Whitney U, gecorrigeerd voor het aantal maten. Lager is beter."
        )

    def _render_versions(self):
        versions = self._result.versions
        st.subheader("Alle herschrijvingen")
        if not versions:
            st.caption("Er zijn geen herschrijvingen gemaakt.")
            return
        st.dataframe(
            [self._version_row(version) for version in versions],
            hide_index=True,
            column_config={
                metric.label: st.column_config.NumberColumn(format="%.2f", help=metric.scale)
                for metric in Metrics.ALL
            },
            alt=(
                f"De {len(versions)} herschrijvingen met hun nadruk, of de feiten "
                "behouden bleven, of ze zijn aangenomen en hun gemiddelde scores op het "
                f"selectiepanel. Aangenomen: {sum(v.accepted for v in versions)}"
            ),
        )
        by_label = {version.label: version for version in versions}
        label = st.selectbox(
            "Bekijk een herschrijving",
            options=list(by_label),
            key=f"climb_version_{self._result.run_id}",
        )
        version = by_label[label]
        if version.rejection is not None:
            st.caption(version.rejection)
        with st.container(border=True):
            st.markdown(version.letter)

    def _version_row(self, version: LetterVersion) -> dict[str, object]:
        means = version.evaluation.means() if version.evaluation is not None else {}
        return {
            "Versie": version.label,
            "Nadruk": version.focus,
            "Feiten": FactCheckLabel.of(version.fact_check),
            "Uitkomst": "aangenomen" if version.accepted else version.rejection,
        } | {metric.label: means.get(metric.key) for metric in Metrics.ALL}

    def _number(self, value: float) -> str:
        return f"{value:.2f}".replace(".", ",")


class FindingsView:
    def __init__(self, reactions: list[PersonaReaction]):
        self._reactions = reactions

    def render(self):
        st.header("Bevindingen over de brief")
        st.caption(
            "Afgeleid uit hoe elke burger de brief las. Alleen problemen waar een "
            "burger zelf tegenaan liep."
        )
        self._render_summary()
        passages_column, missing_column = st.columns(2, gap="large")
        with passages_column:
            self._render_grouped(
                "Onduidelijke passages",
                {r.name: r.findings.unclear_passages for r in self._reactions},
                "Geen burger liep vast op een passage.",
                quote=True,
            )
        with missing_column:
            self._render_grouped(
                "Ontbrekende informatie",
                {r.name: r.findings.missing_information for r in self._reactions},
                "Geen burger miste informatie.",
                quote=False,
            )

    def _render_summary(self):
        rows = [
            {
                "Burger": reaction.name,
                "Ernst": reaction.findings.severity,
                "Begrepen actie": reaction.findings.understood_action,
                "Begrepen termijn": reaction.findings.understood_deadline,
                "Toon": reaction.findings.tone,
            }
            | (
                {"Doel begrepen": reaction.findings.purpose_understood}
                if reaction.findings.purpose_understood is not None
                else {}
            )
            for reaction in self._reactions
        ]
        st.dataframe(
            rows,
            hide_index=True,
            alt="Per burger: ernst van de problemen, wat de burger denkt te moeten doen, "
            "de begrepen termijn en hoe de toon overkwam",
        )

    def _render_grouped(
        self, title: str, items_by_name: dict[str, list[str]], empty: str, quote: bool
    ):
        grouped = FindingGroups.by_item(items_by_name)
        with st.container(border=True, height="stretch"):
            st.subheader(title)
            if not grouped:
                st.caption(empty)
            for item, names in grouped.items():
                text = f"> {item}" if quote else f"- {item}"
                st.markdown(text)
                st.caption(f"Genoemd door {', '.join(names)}")


class CallView:
    CITIZEN_AVATAR = ":material/person:"
    HELPDESK_AVATAR = ":material/support_agent:"

    def __init__(self, reactions: list[PersonaReaction], knowledge: str | None):
        self._calls = {r.name: r.call for r in reactions if r.call is not None}
        self._knowledge = knowledge

    def render(self):
        st.header("Telefoongesprek met de gemeente")
        if not self._calls:
            st.info(
                "Upload bronbestanden of geef een codebase op om burgers na het lezen "
                "de gemeente te laten bellen.",
                title="Geen gesprekken",
                icon=":material/call:",
            )
            return
        st.caption(
            "Na het lezen belde elke burger het Klantcontactcentrum. De medewerker "
            f"antwoordt alleen uit de kennisbank: {self._knowledge}."
        )
        self._render_questions()
        tabs = st.tabs(list(self._calls))
        for tab, (name, call) in zip(tabs, self._calls.items()):
            with tab:
                self._render_call(call)

    def _render_questions(self):
        rows = [
            {
                "Burger": name,
                "Vraag": question.question,
                "Oorzaak": question.cause,
                "Beantwoord": question.answered,
                "Antwoord van de gemeente": question.answer,
            }
            for name, call in self._calls.items()
            for question in call.findings.questions
        ]
        if not rows:
            st.caption("Geen burger stelde een vraag.")
            return
        st.dataframe(
            rows,
            hide_index=True,
            alt="Vragen die burgers de gemeente stelden over de brief, waarom ze die "
            "moesten stellen en of de gemeente ze kon beantwoorden",
        )

    def _render_call(self, call: HelpdeskCall):
        st.markdown(f"**Na het gesprek weet de burger wat te doen:** {call.findings.resolved}")
        if not call.turns:
            st.caption("De burger had geen vragen en belde niet.")
        for index, turn in enumerate(call.turns):
            avatar = self.CITIZEN_AVATAR if index % 2 == 0 else self.HELPDESK_AVATAR
            with st.chat_message(turn.speaker, avatar=avatar):
                st.markdown(f"**{turn.speaker}**")
                st.markdown(turn.text)


class TranscriptView:
    def __init__(self, reactions: list[PersonaReaction]):
        self._reactions = reactions

    def render(self):
        st.header("Leesonderzoek per burger")
        tabs = st.tabs([reaction.name for reaction in self._reactions])
        for tab, reaction in zip(tabs, self._reactions):
            with tab:
                for answer in reaction.answers:
                    self._render_answer(reaction.name, answer)

    def _render_answer(self, name: str, answer: ReadingAnswer):
        with st.container(border=True):
            st.markdown(f"**{answer.question.title}**")
            for statement in answer.statements:
                st.markdown(statement)
            if not answer.statements:
                st.caption(f"{name} heeft niets gezegd.")
            if answer.thoughts:
                with st.expander("Gedachten"):
                    for thought in answer.thoughts:
                        st.markdown(f"_{thought}_")


BurgerSimApp().render()

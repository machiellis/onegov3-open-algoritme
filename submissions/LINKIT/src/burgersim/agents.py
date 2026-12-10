"""TinyTroupe agents with the long-term memory each role actually needs.

TinyTroupe switches memory consolidation and the per-action memory search on
or off for all agents at once, through its global config. Agents here make that
choice per role instead, so citizens can run in parallel with the helpdesk
without one role's setting leaking into the other's.
"""

from tinytroupe.agent import TinyPerson


class NonConsolidatingPerson(TinyPerson):
    """An agent that closes episodes without summarising them into semantic memory.

    TinyTroupe's version makes an extra model call per long turn to summarise
    the episode, then embeds and stores the summary. This keeps only the episode
    bookkeeping of that method.
    """

    def consolidate_episode_memories(self) -> bool:
        if self._current_episode_event_count <= self.MIN_EPISODE_LENGTH:
            return False
        self.episodic_memory.commit_episode()
        self._current_episode_event_count = 0
        return True


class KnowledgeBoundPerson(NonConsolidatingPerson):
    """An agent whose semantic memory holds only the knowledge it was given.

    Consolidating would mix summaries of its own answers, made-up ones included,
    into the index of sources, and retrieve them later as if they were sources.
    The per-action memory search stays on: it is what grounds the agent in them.
    """


class CitizenPerson(NonConsolidatingPerson):
    """A citizen whose memory is the conversation itself.

    The letter stays in the prompt through the episodic memory's fixed prefix,
    and a citizen has no documents to look things up in. The per-action memory
    search would cost an embedding request per action for nothing, and with it
    off, consolidated memories would never be read.
    """

    def retrieve_relevant_memories_for_current_context(self, top_k: int = 7) -> list:
        return []

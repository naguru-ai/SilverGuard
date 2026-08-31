from typing import Any, Dict

from agent.profile_intake import process_profile_message
from agent.profile_routing import decide_profile_next_action


class IntakeAgent:
    """
    Specialized agent responsible for conversational
    profile intake and determining profile readiness.

    LLM responsibility:
        Interpret natural-language user input.

    Deterministic responsibility:
        Merge, validate, and determine missing/invalid fields.
    """

    name = "intake_agent"

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:

        profile_update = process_profile_message(state)

        working_state = dict(state)
        working_state.update(profile_update)

        routing_update = decide_profile_next_action(
            working_state
        )

        return {
            **profile_update,
            **routing_update,
        }


intake_agent = IntakeAgent()

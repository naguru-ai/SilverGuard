from typing import TypedDict, Optional, List, Dict, Any


class SilverGuardAgentState(TypedDict):
    # -----------------------------
    # Conversation / session
    # -----------------------------
    messages: List[Dict[str, Any]]
    user_id: Optional[str]
    memory_context: List[Dict[str, Any]]

    # -----------------------------
    # Structured user profile
    # -----------------------------
    state: Optional[str]
    age: Optional[int]
    monthly_income: Optional[float]
    countable_resources: Optional[float]
    care_type: Optional[str]
    disability_status: Optional[bool]
    texas_resident: Optional[bool]

    # -----------------------------
    # Profile control
    # -----------------------------
    missing_fields: List[str]
    profile_errors: List[str]
    profile_confirmed: bool

    # -----------------------------
    # Policy / tool results
    # -----------------------------
    retrieved_policy: List[Dict[str, Any]]
    policy_supported: bool
    active_rules: List[Dict[str, Any]]
    financial_result: Optional[Dict[str, Any]]
    requirements_result: Optional[List[Dict[str, Any]]]

    # -----------------------------
    # Reliability / workflow control
    # -----------------------------
    next_action: Optional[str]
    assistant_response: Optional[str]
    tool_error: Optional[str]
    retry_count: int
    needs_human_review: bool

    # -----------------------------
    # Final output
    # -----------------------------
    assessment_status: Optional[str]
    assessment_summary: Optional[str]
    next_steps: List[str]
    review_status: Optional[str]
    review_notes: List[str]
    agent_path: List[str]

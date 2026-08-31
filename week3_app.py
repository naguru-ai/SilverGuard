import json
import uuid

import streamlit as st
from langgraph.types import Command

from agent.multi_agent_graph import multi_agent_graph as silverguard_graph


st.set_page_config(
    page_title="SilverGuard AI",
    page_icon="🛡️",
    layout="centered",
)

st.title("🛡️ SilverGuard AI")
st.caption(
    "Texas Medicaid Long-Term Care — Preliminary Eligibility Match"
)


def new_case_id():
    return f"SG-{uuid.uuid4().hex[:8].upper()}"


def format_display_value(value):
    """Convert mixed rule-result values into safe UI text."""

    if isinstance(value, (dict, list)):
        return json.dumps(value, sort_keys=True)

    if value is None:
        return ""

    return str(value)


def reset_ui(case_id=None):
    st.session_state.case_id = case_id or new_case_id()
    st.session_state.user_id = f"user-{uuid.uuid4()}"
    st.session_state.chat_history = []
    st.session_state.latest_result = None


if "case_id" not in st.session_state:
    reset_ui()

if st.session_state.get("case_message"):
    st.success(st.session_state["case_message"])


# ---------------------------------
# Sidebar: case management
# ---------------------------------

with st.sidebar:
    st.subheader("Case")

    st.write(f"**Current Case ID:** `{st.session_state.case_id}`")

    if st.button("Start New Case"):
        reset_ui()
        st.session_state.case_message = (
            f"New case {st.session_state.case_id} started successfully."
        )
        st.rerun()

    st.divider()

    st.write("**Resume Existing Case**")

    resume_case_id = st.text_input(
        "Case ID",
        placeholder="SG-XXXXXXXX",
    )

    if st.button("Resume Case"):
        requested_case_id = resume_case_id.strip()

        if not requested_case_id:
            st.warning("Please enter a Case ID to resume.")
        else:
            resume_config = {
                "configurable": {
                    "thread_id": requested_case_id
                }
            }

            try:
                snapshot = silverguard_graph.get_state(
                    resume_config
                )

                if snapshot and snapshot.values:

                    st.session_state.case_id = requested_case_id

                    saved_user_id = snapshot.values.get(
                        "user_id"
                    )

                    if saved_user_id:
                        st.session_state.user_id = saved_user_id

                    st.session_state.latest_result = dict(
                        snapshot.values
                    )

                    st.session_state.chat_history = []

                    saved_response = snapshot.values.get(
                        "assistant_response"
                    )

                    if saved_response:
                        st.session_state.chat_history.append(
                            {
                                "role": "assistant",
                                "content": saved_response,
                            }
                        )

                    st.session_state.case_message = (
                        f"Case {requested_case_id} resumed successfully."
                    )
                    st.rerun()

                else:
                    st.error(
                        "No saved case was found with that Case ID."
                    )

            except Exception:
                st.error(
                    "SilverGuard could not resume that case."
                )


config = {
    "configurable": {
        "thread_id": st.session_state.case_id
    }
}


# ---------------------------------
# Display chat history
# ---------------------------------

for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.write(message["content"])


# ---------------------------------
# Display latest structured result
# ---------------------------------

result = st.session_state.latest_result

if result:

    # Human-in-the-loop interrupt
    if "__interrupt__" in result:

        interrupt_value = result["__interrupt__"][0].value

        if interrupt_value.get("type") == "profile_confirmation":

            st.subheader("Confirm Profile")

            profile = interrupt_value["profile"]

            st.json(profile)

            col1, col2 = st.columns(2)

            with col1:
                if st.button(
                    "Confirm",
                    type="primary",
                    width="stretch",
                ):
                    with st.spinner(
                        "Running the preliminary assessment..."
                    ):
                        resumed = silverguard_graph.invoke(
                            Command(resume="confirm"),
                            config=config,
                        )

                    st.session_state.latest_result = resumed

                    response = resumed.get("assistant_response")

                    if response:
                        st.session_state.chat_history.append(
                            {
                                "role": "assistant",
                                "content": response,
                            }
                        )

                    st.rerun()

            with col2:
                if st.button(
                    "Edit",
                    width="stretch",
                ):
                    with st.spinner(
                        "Preparing the profile for editing..."
                    ):
                        resumed = silverguard_graph.invoke(
                            Command(resume="edit"),
                            config=config,
                        )

                    st.session_state.latest_result = resumed

                    response = resumed.get("assistant_response")

                    if response:
                        st.session_state.chat_history.append(
                            {
                                "role": "assistant",
                                "content": response,
                            }
                        )

                    st.rerun()

    # Final assessment
    elif result.get("assessment_status"):

        st.subheader("Preliminary Eligibility Match")

        st.write(
            f"**Status:** `{result['assessment_status']}`"
        )

        requirements = result.get("requirements_result") or []

        if requirements:
            st.subheader("Requirement Results")

            rows = []

            for item in requirements:
                rows.append(
                    {
                        "Requirement": item.get("requirement"),
                        "Status": item.get("status"),
                        "Profile Value": format_display_value(item.get("profile_value")),
                        "Rule Value": format_display_value(item.get("rule_value")),
                    }
                )

            st.dataframe(
                rows,
                width="stretch",
                hide_index=True,
            )

        next_steps = result.get("next_steps") or []

        if next_steps:
            st.subheader("Next Steps")

            for step in next_steps:
                st.write(f"- {step}")

        if result.get("needs_human_review"):
            st.warning(
                "One or more requirements need human or official review."
            )

        st.info(
            "This is a preliminary eligibility match assessment. "
            "Texas HHSC makes the official eligibility determination."
        )


# ---------------------------------
# User input
# ---------------------------------

user_message = st.chat_input(
    "Describe the person's situation or answer SilverGuard's question..."
)

if user_message:

    st.session_state.chat_history.append(
        {
            "role": "user",
            "content": user_message,
        }
    )

    graph_input = {
        "user_id": st.session_state.user_id,
        "messages": [
            {
                "role": "user",
                "content": user_message,
            }
        ],
    }

    with st.spinner(
        "SilverGuard is reviewing your information..."
    ):
        result = silverguard_graph.invoke(
            graph_input,
            config=config,
        )

    st.session_state.latest_result = result

    response = result.get("assistant_response")

    if response:
        st.session_state.chat_history.append(
            {
                "role": "assistant",
                "content": response,
            }
        )

    st.rerun()

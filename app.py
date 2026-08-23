import streamlit as st

from silverguard_graph import graph


st.set_page_config(
    page_title="SilverGuard AI",
    page_icon="🛡️",
    layout="centered"
)


st.title("🛡️ SilverGuard AI")

st.write(
    "Ask questions about Texas Medicaid long-term care policy. "
    "Answers are grounded in official Texas HHSC policy documents."
)

st.caption(
    "SilverGuard provides policy information only. "
    "Texas HHSC makes official eligibility determinations."
)


question = st.chat_input(
    "Ask a Texas Medicaid long-term care question..."
)


if question:

    with st.chat_message("user"):
        st.write(question)

    initial_state = {
        "question": question,
        "retrieved_matches": [],
        "reranked_matches": [],
        "supported": False,
        "answer": "",
        "source": {}
    }

    with st.spinner("Searching Texas HHSC policy..."):
        result = graph.invoke(initial_state)

    with st.chat_message("assistant"):
        st.write(result["answer"])

        if result["source"]:

            st.divider()

            st.markdown("**Source**")

            st.write(
                f"{result['source']['source']} — "
                f"{result['source']['document']}"
            )

            st.markdown(
                f"[View official Texas HHSC source]"
                f"({result['source']['source_url']})"
            )

        else:

            st.divider()

            st.write(
                "No supporting source was found "
                "in the Texas HHSC corpus."
            )
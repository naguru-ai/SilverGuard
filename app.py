import streamlit as st

from silverguard_graph import graph


st.set_page_config(
    page_title="SilverGuard AI",
    page_icon="🛡️",
    layout="centered"
)


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("🛡️ SilverGuard AI")

st.subheader("Texas Medicaid Long-Term Care Policy Copilot")

st.write(
    "SilverGuard helps families and caregivers understand "
    "Texas Medicaid long-term-care policy using official "
    "Texas HHSC documents."
)

st.info(
    "📚 Current knowledge base: Texas HHSC Medicaid for the Elderly "
    "and People with Disabilities (MEPD) Handbook"
)

st.caption(
    "SilverGuard provides policy information only and does not make "
    "official eligibility determinations. Texas HHSC makes final "
    "eligibility decisions."
)


# --------------------------------------------------
# EXAMPLE QUESTIONS
# --------------------------------------------------

st.markdown("### Try asking")

st.markdown(
    """
- **What is the Texas Medicaid resource limit for one person?**
- **What does countable income mean?**
- **Is one vehicle excluded from countable resources?**
- **What are the requirements for Home and Community-Based Services?**
"""
)


# --------------------------------------------------
# CHAT
# --------------------------------------------------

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

        # ------------------------------------------
        # GROUNDING STATUS
        # ------------------------------------------

        if result["supported"]:
            st.success(
                "✓ Answer supported by retrieved Texas HHSC policy."
            )
        else:
            st.warning(
                "No supporting policy was found in the current corpus."
            )

        # ------------------------------------------
        # PRIMARY SOURCE
        # ------------------------------------------

        if result["source"]:

            st.divider()

            st.markdown("### Primary Source")

            st.write(
                f"{result['source']['source']} — "
                f"{result['source']['document']}"
            )

            st.markdown(
                f"[View official Texas HHSC source]"
                f"({result['source']['source_url']})"
            )

            # --------------------------------------
            # ADDITIONAL RETRIEVED DOCUMENTS
            # --------------------------------------

            additional_sources = []
            seen_documents = {
                (
                    result["source"]["source"],
                    result["source"]["document"],
                    result["source"]["source_url"]
                )
            }

            for match in result["reranked_matches"]:

                metadata = match["metadata"]

                key = (
                    metadata["source"],
                    metadata["document"],
                    metadata["source_url"]
                )

                if key not in seen_documents:

                    seen_documents.add(key)

                    additional_sources.append(
                        {
                            "source": metadata["source"],
                            "document": metadata["document"],
                            "source_url": metadata["source_url"]
                        }
                    )

            if additional_sources:

                st.markdown("### Additional Retrieved Policy Sources")

                for source in additional_sources:

                    st.write(
                        f"{source['source']} — "
                        f"{source['document']}"
                    )

                    st.markdown(
                        f"[View official Texas HHSC source]"
                        f"({source['source_url']})"
                    )

    
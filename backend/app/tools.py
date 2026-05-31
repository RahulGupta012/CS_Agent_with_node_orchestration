from rag_retriver import retriever


def search_policy(query: str) -> str:

    docs = retriever.invoke(query)

    if not docs:
        return "No policy information found."

    context = "\n\n".join(
        [doc.page_content for doc in docs]
    )

    return context
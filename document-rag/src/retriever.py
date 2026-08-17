from langchain_community.vectorstores import FAISS


def create_retriever(chunks, embeddings):

    # FAISS stores the embedding vectors and allows
    # us to search for the chunks most similar to a question.
    vector_store = FAISS.from_documents(
        documents=chunks,
        embedding=embeddings,
    )

    # Convert FAISS into a LangChain retriever.
    #
    # k=5 means:
    # retrieve the 5 chunks that are most similar
    # to the user's question.
    retriever = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={
            "k": 5
        },
    )

    return retriever
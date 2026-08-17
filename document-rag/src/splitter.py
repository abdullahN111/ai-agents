from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_documents(documents):

    # Split the PDF pages into smaller chunks.
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100,
    )

    # LangChain Documents go in → smaller Documents come out.
    chunks = splitter.split_documents(documents)

    return chunks
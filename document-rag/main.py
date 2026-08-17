import os
import tempfile

import streamlit as st
from langchain_community.document_loaders import PyPDFLoader

from src.splitter import split_documents
from src.embeddings import create_embeddings
from src.retriever import create_retriever
from src.chatbot import ask_question


# =================================================
# PAGE CONFIGURATION
# =================================================

st.set_page_config(
    page_title="Document RAG",
    page_icon="📚",
    layout="wide",
)


# =================================================
# CUSTOM CSS
# =================================================

st.markdown(
    """
    <style>

    /* Main application area */
    .block-container {
        max-width: 1100px;
        padding-top: 2rem;
        padding-bottom: 4rem;
    }


    /* Main title */
    .main-title {
        font-size: 2.4rem;
        font-weight: 700;
        margin-bottom: 0.2rem;
    }


    /* Subtitle */
    .subtitle {
        font-size: 1.05rem;
        opacity: 0.7;
        margin-bottom: 2rem;
    }


    /* Document information box */
    .document-card {
        padding: 1rem 1.2rem;
        border-radius: 12px;
        border: 1px solid rgba(128, 128, 128, 0.25);
        margin-bottom: 1.5rem;
    }


    /* Source text */
    .source-text {
        font-size: 0.85rem;
        opacity: 0.7;
        margin-top: 0.8rem;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# =================================================
# HEADER
# =================================================

st.markdown(
    '<div class="main-title">📚 Document RAG</div>',
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="subtitle">
    Upload a PDF and ask questions about its contents.
    Answers are generated using information retrieved from your document.
    </div>
    """,
    unsafe_allow_html=True,
)


# =================================================
# SESSION STATE
# =================================================

# Store the FAISS retriever.
if "retriever" not in st.session_state:
    st.session_state.retriever = None


# Store the conversation.
if "messages" not in st.session_state:
    st.session_state.messages = []


# Store the current document name.
if "document_name" not in st.session_state:
    st.session_state.document_name = None


# Store document statistics.
if "chunk_count" not in st.session_state:
    st.session_state.chunk_count = 0


# =================================================
# SIDEBAR
# =================================================

with st.sidebar:

    st.header("📄 Document")

    uploaded_file = st.file_uploader(
        "Upload a PDF",
        type=["pdf"],
    )


    if uploaded_file:

        st.write(
            f"**File:** {uploaded_file.name}"
        )

        file_size = uploaded_file.size / (1024 * 1024)

        st.write(
            f"**Size:** {file_size:.2f} MB"
        )


        if st.button(
            "⚡ Process PDF",
            use_container_width=True,
        ):

            try:

                with st.spinner(
                    "Processing your document..."
                ):

                    # -----------------------------------------
                    # Save uploaded PDF temporarily
                    # -----------------------------------------

                    with tempfile.NamedTemporaryFile(
                        delete=False,
                        suffix=".pdf",
                    ) as temp_file:

                        temp_file.write(
                            uploaded_file.getvalue()
                        )

                        temp_file_path = temp_file.name


                    # -----------------------------------------
                    # Load PDF
                    # -----------------------------------------

                    loader = PyPDFLoader(
                        temp_file_path
                    )

                    documents = loader.load()


                    # -----------------------------------------
                    # Split document
                    # -----------------------------------------

                    chunks = split_documents(
                        documents
                    )


                    # -----------------------------------------
                    # Create embeddings
                    # -----------------------------------------

                    embeddings = create_embeddings()


                    # -----------------------------------------
                    # Create FAISS retriever
                    # -----------------------------------------

                    retriever = create_retriever(
                        chunks,
                        embeddings,
                    )


                    # -----------------------------------------
                    # Save everything in session state
                    # -----------------------------------------

                    st.session_state.retriever = retriever

                    st.session_state.document_name = (
                        uploaded_file.name
                    )

                    st.session_state.chunk_count = (
                        len(chunks)
                    )


                    # New document = new conversation
                    st.session_state.messages = []


                    # -----------------------------------------
                    # Remove temporary file
                    # -----------------------------------------

                    os.remove(
                        temp_file_path
                    )


                st.success(
                    "PDF processed successfully!"
                )

            except Exception as e:

                st.error(
                    f"Error while processing PDF: {e}"
                )


    # -------------------------------------------------
    # Document status
    # -------------------------------------------------

    if st.session_state.retriever:

        st.divider()

        st.success("Document ready")

        st.write(
            f"**Document:** "
            f"{st.session_state.document_name}"
        )

        st.write(
            f"**Chunks:** "
            f"{st.session_state.chunk_count}"
        )


        # Clear conversation
        if st.button(
            "🗑️ Clear Chat",
            use_container_width=True,
        ):

            st.session_state.messages = []

            st.rerun()


# =================================================
# MAIN CHAT AREA
# =================================================

if st.session_state.retriever:

    st.subheader(
        "💬 Ask questions about your document"
    )


    # -------------------------------------------------
    # Display previous messages
    # -------------------------------------------------

    for message in st.session_state.messages:

        with st.chat_message(
            message["role"]
        ):

            st.markdown(
                message["content"]
            )


            # Show sources for assistant messages
            if (
                message["role"] == "assistant"
                and message.get("sources")
            ):

                st.markdown(
                    '<div class="source-text">'
                    "📌 Sources: "
                    + ", ".join(
                        message["sources"]
                    )
                    + "</div>",
                    unsafe_allow_html=True,
                )


    # -------------------------------------------------
    # Chat input
    # -------------------------------------------------

    question = st.chat_input(
        "Ask something about the document..."
    )


    if question:

        # ---------------------------------------------
        # Save user message
        # ---------------------------------------------

        st.session_state.messages.append(
            {
                "role": "user",
                "content": question,
            }
        )


        # Show user message immediately
        with st.chat_message("user"):

            st.markdown(question)


        # ---------------------------------------------
        # Generate answer
        # ---------------------------------------------

        with st.chat_message("assistant"):

            with st.spinner(
                "Searching the document..."
            ):

                result = ask_question(
                    st.session_state.retriever,
                    question,
                    st.session_state.messages[:-1],
                )


            answer = result["answer"]

            documents = result["documents"]


            # -----------------------------------------
            # Display answer
            # -----------------------------------------

            st.markdown(answer)


            # -----------------------------------------
            # Build source list
            # -----------------------------------------

            sources = []

            for document in documents:

                page = document.metadata.get(
                    "page"
                )

                if page is not None:

                    source = (
                        f"Page {page + 1}"
                    )

                else:

                    source = "Unknown page"


                if source not in sources:

                    sources.append(source)


            # -----------------------------------------
            # Display sources
            # -----------------------------------------

            if sources:

                st.markdown(
                    '<div class="source-text">'
                    "📌 Sources: "
                    + ", ".join(sources)
                    + "</div>",
                    unsafe_allow_html=True,
                )


        # ---------------------------------------------
        # Save assistant message
        # ---------------------------------------------

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": answer,
                "sources": sources,
            }
        )


else:

    # =================================================
    # EMPTY STATE
    # =================================================

    st.info(
        "👈 Upload a PDF from the sidebar to get started."
    )
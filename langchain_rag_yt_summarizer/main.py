import streamlit as st

from src.transcript import get_transcript
from src.rag import create_retriever
from src.chatbot import ask_question


st.set_page_config(
    page_title="YouTube RAG Chatbot",
    layout="wide",
)

st.title("🎥 YouTube RAG Chatbot")

video_url = st.text_input(
    "Paste YouTube URL"
)

if "retriever" not in st.session_state:
    st.session_state.retriever = None


if st.button("Load Video"):

    with st.spinner("Downloading transcript..."):

        transcript = get_transcript(video_url)

        st.session_state.retriever = create_retriever(
            transcript
        )

    st.success("Video indexed successfully!")


question = st.chat_input(
    "Ask about the video..."
)

if (
    question
    and st.session_state.retriever
):

    with st.chat_message("user"):
        st.write(question)

    answer = ask_question(
        st.session_state.retriever,
        question,
    )

    with st.chat_message("assistant"):
        st.write(answer)
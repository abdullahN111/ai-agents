import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate


# Load variables from .env
load_dotenv()


# Create our Groq LLM
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0,

    api_key=os.getenv("GROQ_API_KEY"),
)


# -------------------------------------------------
# Prompt
# -------------------------------------------------

prompt = PromptTemplate(
    template="""
You are a strict document question-answering assistant.

Your job is to answer the user's question using ONLY
the information contained in the provided document context.

IMPORTANT RULES:

1. Do NOT use outside knowledge.
2. Do NOT guess.
3. Do NOT make assumptions.
4. Do NOT infer information that is not supported by the context.
5. If the answer is not clearly supported by the context,
   say exactly:

"I don't know based on the provided document." (Although you can response simple hello hey too and some greetings but not over response.)

6. If the document contains specific names, numbers,
   products, specifications, dates, or lists, preserve
   the information accurately.
7. Give a direct answer to the user's question.
8. Do not mention that you are an AI unless necessary.

DOCUMENT CONTEXT:

{context}

CONVERSATION HISTORY:

{chat_history}

CURRENT QUESTION:

{question}

ANSWER:
""",
    input_variables=[
        "context",
        "chat_history",
        "question",
    ],
)


def ask_question(
    retriever,
    question: str,
    chat_history: list,
):

    # -------------------------------------------------
    # Retrieve relevant document chunks
    # -------------------------------------------------

    documents = retriever.invoke(question)


    # -------------------------------------------------
    # Build context
    # -------------------------------------------------

    context_parts = []

    for document in documents:

        # Get the PDF page number from metadata.
        # PyPDFLoader normally stores page numbers starting
        # from 0, so we add 1 for the human-readable page.
        page = document.metadata.get("page")

        if page is not None:
            page_number = page + 1
            source = f"Page {page_number}"
        else:
            source = "Unknown page"


        context_parts.append(
            f"[{source}]\n{document.page_content}"
        )


    context = "\n\n".join(context_parts)


    # -------------------------------------------------
    # Format previous conversation
    # -------------------------------------------------

    history_text = ""

    for message in chat_history:

        role = message["role"].capitalize()
        content = message["content"]

        history_text += (
            f"{role}: {content}\n"
        )


    # If there is no previous conversation
    if not history_text:
        history_text = "No previous conversation."


    # -------------------------------------------------
    # Create final prompt
    # -------------------------------------------------

    final_prompt = prompt.invoke(
        {
            "context": context,
            "chat_history": history_text,
            "question": question,
        }
    )


    # -------------------------------------------------
    # Ask the LLM
    # -------------------------------------------------

    response = llm.invoke(final_prompt)


    return {
        "answer": response.content,
        "documents": documents,
    }
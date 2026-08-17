import os

from dotenv import load_dotenv

from langchain_core.prompts import PromptTemplate

from langchain_groq import ChatGroq

load_dotenv()


prompt = PromptTemplate(
    template="""
You are a helpful assistant.

Answer ONLY from the provided transcript.

If the answer is not in the transcript,
say you don't know.

Context:
{context}

Question:
{question}

Answer:
""",
    input_variables=[
        "context",
        "question",
    ],
)


def get_llm():
    return ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0.2,
        api_key=os.getenv("GROQ_API_KEY"),
    )


def ask_question(
    retriever,
    question: str,
):

    docs = retriever.invoke(question)

    context = "\n\n".join(
        doc.page_content
        for doc in docs
    )

    final_prompt = prompt.invoke(
        {
            "context": context,
            "question": question,
        }
    )

    llm = get_llm()

    answer = llm.invoke(final_prompt)

    return answer.content
from langchain_community.document_loaders import PyPDFLoader


def load_uploaded_pdf(uploaded_file):

    # Temporarily save the uploaded PDF
    temp_path = "temp_uploaded.pdf"

    with open(temp_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    # Load the PDF page by page
    loader = PyPDFLoader(temp_path)

    documents = loader.load()

    return documents
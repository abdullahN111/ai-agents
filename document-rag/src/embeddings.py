from langchain_huggingface import HuggingFaceEmbeddings

def create_embeddings():
    
    # Load a pretrained embedding model.
    # It converts text into numerical vectors.
    
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    
    return embeddings
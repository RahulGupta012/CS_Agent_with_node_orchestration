from langchain_chroma import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

#setuping the chroma db.

vector_store = Chroma(
    persist_directory="./chroma_db",
    embedding_function=embeddings
)

retriever = vector_store.as_retriever()

# docs = retriever.invoke(
#     "Can final sale products be refunded?"
# )

# for doc in docs:
#     print(doc.page_content)
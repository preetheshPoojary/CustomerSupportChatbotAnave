import os
import json
import psycopg2
from dotenv import load_dotenv
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings

def prepare_documents():
    load_dotenv()
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "tazarov/all-minilm-l6-v2-f32")

    def create_text_loader(file_path):
        return TextLoader(file_path, encoding='utf-8')

    loader = DirectoryLoader(
        path="data",
        glob="*.md",
        loader_cls=create_text_loader
    )

    documents = loader.load()
    print(f"Loaded {len(documents)} documents")

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150,
        separators=["\n\n", "\n", " ", ""],
    )

    chunks = text_splitter.split_documents(documents)
    print(f"Total chunks created: {len(chunks)}")

    embedding_model = OllamaEmbeddings(model=EMBEDDING_MODEL)

    prepared_rows = []
    for i, chunk in enumerate(chunks):
        embedding_vector = embedding_model.embed_query(chunk.page_content)

        metadata = chunk.metadata.copy()
        metadata["chunk_index"] = i
        metadata["source_file"] = metadata.get("source", None)

        prepared_rows.append({
            "content": chunk.page_content,
            "metadata": metadata,
            "embedding": embedding_vector
        })

    print(f"Prepared {len(prepared_rows)} rows for database insertion.")
    return prepared_rows

def ingest_data():
    load_dotenv()
    DATABASE_URL = os.getenv("DATABASE_URL")
    
    prepared_rows = prepare_documents()
    
    conn = psycopg2.connect(DATABASE_URL)
    cursor = conn.cursor()
    
    query = """
        INSERT INTO documents (content, metadata, embedding)
        VALUES (%s, %s, %s)
    """
    
    for row in prepared_rows:
        cursor.execute(
            query,
            (
                row["content"],
                json.dumps(row["metadata"]),
                row["embedding"]
            )
        )
    
    conn.commit()
    cursor.close()
    conn.close()
    
    print("Data ingestion completed!")

if __name__ == "__main__":
    ingest_data()
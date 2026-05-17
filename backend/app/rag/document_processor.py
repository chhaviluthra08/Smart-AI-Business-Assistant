import os
import shutil
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

VECTOR_STORE_DIR = "./chroma_db"
UPLOAD_DIR = "./uploads"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(VECTOR_STORE_DIR, exist_ok=True)

class DocumentProcessor:
    def __init__(self):
        self.embeddings = OpenAIEmbeddings(openai_api_key=settings.OPENAI_API_KEY)
        self.vector_store = Chroma(
            embedding_function=self.embeddings,
            persist_directory=VECTOR_STORE_DIR
        )

    def process_file(self, file_path: str, user_id: int):
        try:
            logger.info(f"Processing file {file_path} for user {user_id}")
            
            # 1. Load Document
            if file_path.endswith('.pdf'):
                loader = PyPDFLoader(file_path)
            elif file_path.endswith('.txt') or file_path.endswith('.md'):
                loader = TextLoader(file_path)
            else:
                raise ValueError("Unsupported file type")
                
            documents = loader.load()
            
            # Add metadata
            for doc in documents:
                doc.metadata["user_id"] = user_id
                doc.metadata["source"] = file_path

            # 2. Semantic Chunking
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000,
                chunk_overlap=200,
                separators=["\n\n", "\n", " ", ""]
            )
            chunks = text_splitter.split_documents(documents)
            
            # 3. Store in Chroma
            self.vector_store.add_documents(chunks)
            
            return True
        except Exception as e:
            logger.error(f"Error processing file {file_path}: {e}")
            return False

    def retrieve(self, query: str, user_id: int, k: int = 4):
        # We only want to retrieve documents belonging to the user
        retriever = self.vector_store.as_retriever(
            search_kwargs={"k": k, "filter": {"user_id": user_id}}
        )
        return retriever.invoke(query)

processor = DocumentProcessor()

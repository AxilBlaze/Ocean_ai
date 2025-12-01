import os
import shutil
from typing import List, Optional
from langchain_community.document_loaders import (
    UnstructuredMarkdownLoader,
    TextLoader,
    UnstructuredHTMLLoader,
    PyPDFLoader
)
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document

class KnowledgeBase:
    def __init__(self, persist_directory: str = "./chroma_db"):
        self.persist_directory = persist_directory
        self.embeddings = OpenAIEmbeddings()
        self.vector_store = None

    def load_documents_from_paths(self, file_paths: List[str]) -> List[Document]:
        """
        Load documents from file paths.
        """
        documents = []
        for file_path in file_paths:
            try:
                if file_path.endswith(".md"):
                    loader = TextLoader(file_path, encoding='utf-8')
                elif file_path.endswith(".txt"):
                    loader = TextLoader(file_path, encoding='utf-8')
                elif file_path.endswith(".html"):
                    loader = UnstructuredHTMLLoader(file_path)
                elif file_path.endswith(".pdf"):
                    loader = PyPDFLoader(file_path)
                else:
                    continue 

                docs = loader.load()
                documents.extend(docs)
            except Exception as e:
                print(f"Error loading {file_path}: {e}")
        return documents

    def build_knowledge_base_from_paths(self, file_paths: List[str]):
        """
        Build KB from file paths (for API usage).
        """
        if not file_paths:
            return "No files provided."

        documents = self.load_documents_from_paths(file_paths)
        if not documents:
            return "No valid documents found to process."

        chunks = self.chunk_documents(documents)

        self.vector_store = Chroma.from_documents(
            documents=chunks,
            embedding=self.embeddings,
            persist_directory=self.persist_directory
        )
        
        return f"Successfully processed {len(file_paths)} files into {len(chunks)} chunks."

    def load_documents(self, files: List) -> List[Document]:
        """
        Load documents from Streamlit UploadedFile objects.
        """
        documents = []
        temp_dir = "temp_uploads"
        os.makedirs(temp_dir, exist_ok=True)
        
        temp_paths = []
        for file in files:
            file_path = os.path.join(temp_dir, file.name)
            with open(file_path, "wb") as f:
                f.write(file.getbuffer())
            temp_paths.append(file_path)

        documents = self.load_documents_from_paths(temp_paths)
            
        shutil.rmtree(temp_dir)
        return documents

    def chunk_documents(self, documents: List[Document]) -> List[Document]:
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        )
        return text_splitter.split_documents(documents)

    def build_knowledge_base(self, files: List):
        """
        Full pipeline: Load -> Chunk -> Embed -> Store
        """
        if not files:
            return "No files provided."

        documents = self.load_documents(files)
        if not documents:
            return "No valid documents found to process."

        chunks = self.chunk_documents(documents)

        # Initialize or update Vector Store
        # Note: Chroma automatically persists if persist_directory is set
        self.vector_store = Chroma.from_documents(
            documents=chunks,
            embedding=self.embeddings,
            persist_directory=self.persist_directory
        )
        
        return f"Successfully processed {len(files)} files into {len(chunks)} chunks."

    def get_retriever(self):
        if not self.vector_store:
            # Try to load existing DB
            if os.path.exists(self.persist_directory):
                self.vector_store = Chroma(
                    persist_directory=self.persist_directory,
                    embedding=self.embeddings
                )
            else:
                return None
        
        return self.vector_store.as_retriever(search_kwargs={"k": 4})

    def clear_database(self):
        if os.path.exists(self.persist_directory):
            shutil.rmtree(self.persist_directory)
            self.vector_store = None
            return "Knowledge base cleared."
        return "Knowledge base was already empty."

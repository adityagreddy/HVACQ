"""
RAG Engine for HVAC Knowledge Base
Handles document loading, embedding, and retrieval.
"""

import os
from typing import List, Optional

try:
    from langchain_chroma import Chroma
except ImportError:
    from langchain_community.vectorstores import Chroma

try:
    from langchain_huggingface import HuggingFaceEmbeddings
except ImportError:
    from langchain_community.embeddings import HuggingFaceEmbeddings

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import TextLoader, DirectoryLoader
from langchain_core.documents import Document


class RAGEngine:
    """Retrieval-Augmented Generation engine for HVAC knowledge."""

    def __init__(
        self,
        docs_path: str = "./hvac_docs",
        chunk_size: int = 700,
        chunk_overlap: int = 150,
        embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2",
        persist_directory: Optional[str] = None
    ):
        self.docs_path = docs_path
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.embedding_model = embedding_model
        self.persist_directory = persist_directory

        self.embeddings = None
        self.vectordb = None
        self._initialized = False

    def initialize(self) -> bool:
        """Initialize the RAG engine with documents."""
        try:
            # Initialize embeddings
            self.embeddings = HuggingFaceEmbeddings(
                model_name=self.embedding_model,
                model_kwargs={'device': 'cpu'},
                encode_kwargs={'normalize_embeddings': True}
            )

            # Check if we have a persisted database
            if self.persist_directory and os.path.exists(self.persist_directory):
                self.vectordb = Chroma(
                    persist_directory=self.persist_directory,
                    embedding_function=self.embeddings
                )
                self._initialized = True
                return True

            # Load and process documents
            documents = self._load_documents()

            if not documents:
                print("Warning: No documents found in knowledge base.")
                # Create empty vectordb for graceful handling
                self.vectordb = Chroma(
                    embedding_function=self.embeddings,
                    persist_directory=self.persist_directory
                )
                self._initialized = True
                return True

            # Split documents
            splitter = RecursiveCharacterTextSplitter(
                chunk_size=self.chunk_size,
                chunk_overlap=self.chunk_overlap,
                separators=["\n\n", "\n", ". ", " ", ""]
            )
            docs = splitter.split_documents(documents)

            # Create vector store
            self.vectordb = Chroma.from_documents(
                documents=docs,
                embedding=self.embeddings,
                persist_directory=self.persist_directory
            )

            self._initialized = True
            return True

        except Exception as e:
            print(f"Error initializing RAG engine: {e}")
            return False

    def _load_documents(self) -> List:
        """Load documents from the knowledge base directory."""
        documents = []

        if not os.path.exists(self.docs_path):
            print(f"Knowledge base path does not exist: {self.docs_path}")
            return documents

        # Load text files
        try:
            txt_loader = DirectoryLoader(
                self.docs_path,
                glob="**/*.txt",
                loader_cls=TextLoader,
                loader_kwargs={'encoding': 'utf-8'}
            )
            documents.extend(txt_loader.load())
        except Exception as e:
            print(f"Error loading .txt files: {e}")

        # Load markdown files
        try:
            md_loader = DirectoryLoader(
                self.docs_path,
                glob="**/*.md",
                loader_cls=TextLoader,
                loader_kwargs={'encoding': 'utf-8'}
            )
            documents.extend(md_loader.load())
        except Exception as e:
            print(f"Error loading .md files: {e}")

        return documents

    def search(self, query: str, k: int = 3) -> str:
        """Search the knowledge base for relevant context."""
        if not self._initialized:
            return "Knowledge base not initialized."

        try:
            docs = self.vectordb.similarity_search(query, k=k)

            if not docs:
                return "No relevant information found in knowledge base."

            context = "\n\n---\n\n".join([doc.page_content for doc in docs])
            return context

        except Exception as e:
            print(f"Error searching knowledge base: {e}")
            return "Error searching knowledge base."

    def add_document(self, text: str, metadata: Optional[dict] = None) -> bool:
        """Add a new document to the knowledge base."""
        if not self._initialized:
            return False

        try:
            doc = Document(page_content=text, metadata=metadata or {})

            splitter = RecursiveCharacterTextSplitter(
                chunk_size=self.chunk_size,
                chunk_overlap=self.chunk_overlap
            )
            docs = splitter.split_documents([doc])

            self.vectordb.add_documents(docs)
            return True

        except Exception as e:
            print(f"Error adding document: {e}")
            return False

    @property
    def is_initialized(self) -> bool:
        return self._initialized

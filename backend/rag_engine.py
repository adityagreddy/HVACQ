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

    def _index_name(self) -> str:
        """Identify the index for these documents and splitting settings."""
        import hashlib
        from pathlib import Path

        digest = hashlib.sha256()
        settings = (self.embedding_model, self.chunk_size, self.chunk_overlap, "v1")
        digest.update(repr(settings).encode("utf-8"))
        root = Path(self.docs_path)
        files = sorted(
            path for path in root.rglob("*")
            if path.is_file() and path.suffix.lower() in {".txt", ".md"}
        ) if root.exists() else []
        for path in files:
            name = path.relative_to(root).as_posix().encode("utf-8")
            content = path.read_bytes()
            digest.update(len(name).to_bytes(8, "big"))
            digest.update(name)
            digest.update(len(content).to_bytes(8, "big"))
            digest.update(content)
        return "hvac-" + digest.hexdigest()[:32]

    def initialize(self) -> bool:
        """Open or complete the index for the current reference documents."""
        if self._initialized:
            return True
        try:
            collection_name = self._index_name()
            self.embeddings = HuggingFaceEmbeddings(
                model_name=self.embedding_model,
                model_kwargs={"device": "cpu"},
                encode_kwargs={"normalize_embeddings": True},
            )
            self.vectordb = Chroma(
                collection_name=collection_name,
                persist_directory=self.persist_directory,
                embedding_function=self.embeddings,
            )
            documents = sorted(
                self._load_documents(), key=lambda doc: doc.metadata.get("source", "")
            )
            splitter = RecursiveCharacterTextSplitter(
                chunk_size=self.chunk_size,
                chunk_overlap=self.chunk_overlap,
                separators=["\n\n", "\n", ". ", " ", ""],
            )
            chunks = splitter.split_documents(documents)
            existing_ids = set(self.vectordb.get(include=[])["ids"])
            missing = [
                (f"chunk-{index}", chunk)
                for index, chunk in enumerate(chunks)
                if f"chunk-{index}" not in existing_ids
            ]
            if missing:
                self.vectordb.add_documents(
                    [chunk for _, chunk in missing], ids=[key for key, _ in missing]
                )
            self._initialized = True
            return True
        except Exception as error:
            print(f"Error initializing RAG engine: {error}")
            self._initialized = False
            return False



    def _load_documents(self) -> List:
        """Load reference files in a stable order."""
        from pathlib import Path

        root = Path(self.docs_path)
        if not root.exists():
            return []
        paths = sorted(
            path for path in root.rglob("*")
            if path.is_file() and path.suffix.lower() in {".txt", ".md"}
        )
        return [
            Document(page_content=path.read_text(encoding="utf-8"), metadata={"source": str(path)})
            for path in paths
        ]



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

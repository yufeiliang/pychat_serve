from app.config import settings
from app.rag.embedding import get_embedding

# =========================
# Chroma实现
# =========================
from langchain_community.vectorstores import Chroma


class VectorStoreService:

    def __init__(self):

        self.store_type = settings.VECTOR_STORE_TYPE

        self.embeddings = get_embedding()

        self.vector_store = self._init_store()

    def _init_store(self):

        if self.store_type == "chroma":

            return Chroma(
                persist_directory=settings.CHROMA_PERSIST_DIR,
                embedding_function=self.embeddings
            )

        raise ValueError(f"不支持的向量库类型: {self.store_type}")

    # =========================
    # 写入
    # =========================
    def add_documents(self, docs):

        self.vector_store.add_documents(docs)

        # chroma需要持久化
        if self.store_type == "chroma":
            self.vector_store.persist()

    # =========================
    # 查询
    # =========================
    def similarity_search(self, query: str, k: int = 3):

        return self.vector_store.similarity_search(
            query,
            k=k
        )
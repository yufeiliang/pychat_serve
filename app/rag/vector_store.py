from app.rag.service.vector_store_service import VectorStoreService

_store = None


def save_to_vector(docs):
    return get_vector_db().add_documents(docs)


def get_vector_db():

    global _store

    if _store is None:
        _store = VectorStoreService()

    return _store
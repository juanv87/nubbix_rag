try:
    from .chunking import leer_documento, chunk_por_secciones, CORPUS
except ImportError:
    from chunking import leer_documento, chunk_por_secciones, CORPUS
import chromadb
from openai import OpenAI
from dotenv import load_dotenv
import numpy as np
from pathlib import Path

load_dotenv(Path(__file__).parent.parent / ".env")
cliente = OpenAI()  # lee OPENAI_API_KEY del entorno
CHROMA_PATH = Path(__file__).parent.parent / "data" / "chroma"

def embeddear_openai(textos, modelo="text-embedding-3-small", tamanio_lote=256):
    """Devuelve (matriz n x dim, tokens). Una fila por texto, en el orden original."""
    vectores = []
    tokens = 0
    for i in range(0, len(textos), tamanio_lote):
        r = cliente.embeddings.create(model=modelo, input=textos[i:i + tamanio_lote])
        # Cada item trae su `index`: se ordena por index en lugar de confiar en el orden de llegada.
        vectores.extend(d.embedding for d in sorted(r.data, key=lambda d: d.index))
        tokens += r.usage.prompt_tokens
    return np.array(vectores, dtype=np.float32), tokens


if __name__ == "__main__":
    documentos = [leer_documento(path) for path in sorted(CORPUS.glob("*.md"))]
    chunks = [
        chunk
        for documento in documentos
        for chunk in chunk_por_secciones(documento)
    ]

    ids = [chunk["id"] for chunk in chunks]
    textos = [chunk["texto"] for chunk in chunks]
    metadatas = [chunk["metadatos"] for chunk in chunks]
    vectores, tokens = embeddear_openai(textos)

    cliente_chroma = chromadb.PersistentClient(path=str(CHROMA_PATH))
    nombres_colecciones = {
        coleccion.name for coleccion in cliente_chroma.list_collections()
    }
    if "nubbix_seccion" in nombres_colecciones:
        cliente_chroma.delete_collection("nubbix_seccion")

    coleccion = cliente_chroma.create_collection(
        name="nubbix_seccion",
        configuration={"hnsw": {"space": "cosine"}},
        embedding_function=None,
        metadata={"modelo": "text-embedding-3-small", "dimensiones": 1536},
    )
    coleccion.upsert(
        ids=ids,
        embeddings=vectores.tolist(),
        documents=textos,
        metadatas=metadatas,
    )

    print(f"Indexados {len(chunks)} chunks ({tokens} tokens).")
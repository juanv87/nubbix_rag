import sys
from pathlib import Path
import chromadb
import argparse

ROOT = Path(__file__).parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ingest.ingest import embeddear_openai

CHROMA_PATH = ROOT / "data" / "chroma"

def buscar(pregunta, k=5):
    cliente = chromadb.PersistentClient(path=str(CHROMA_PATH))
    coleccion = cliente.get_collection(
        name="nubbix_seccion",
        embedding_function=None,
    )
    modelo = coleccion.metadata["modelo"]
    # Generar embedding de la pregunta:
    vector, _ = embeddear_openai([pregunta], modelo=modelo)
    resultados = coleccion.query(
        query_embeddings=[vector[0].tolist()],
        n_results=k,
        include=["documents", "metadatas", "distances"],
    )

    return [
        {
            "id": chunk_id,
            "texto": texto,
            "metadatos": metadatos,
            "similitud": 1 - distancia,
        }
        for chunk_id, texto, metadatos, distancia in zip(
            resultados["ids"][0],
            resultados["documents"][0],
            resultados["metadatas"][0],
            resultados["distances"][0],
        )
    ]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("pregunta")
    parser.add_argument("-k", type=int, default=5)
    args = parser.parse_args()
    for resultado in buscar(args.pregunta, args.k):
        seccion = resultado["metadatos"]["seccion"]
        print(resultado["id"], resultado["similitud"], seccion)
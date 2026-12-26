import hashlib
import re
from pathlib import Path

CORPUS = Path(__file__).parent.parent / "data" / "corpus"

def leer_documento(path):
    texto = path.read_text(encoding="utf-8")
    titulo_doc = next(
        linea[2:].strip()
        for linea in texto.splitlines()
        if linea.startswith("# ")
    )
    return {"doc": path.stem, "titulo_doc": titulo_doc, "texto": texto}


def chunk_por_secciones(documento):
    titulo_doc = documento["titulo_doc"]
    texto = documento["texto"]
    encabezados = list(re.finditer(r"(?m)^##\s+(?P<titulo>.+)$", texto))
    hash_doc = hashlib.sha256(texto.encode("utf-8")).hexdigest()
    chunks = []

    for i, encabezado in enumerate(encabezados, start=1):
        inicio = encabezado.end()
        fin = encabezados[i].start() if i < len(encabezados) else len(texto)
        cuerpo = texto[inicio:fin].strip()
        if cuerpo:
            seccion = encabezado["titulo"].strip()
            ruta = f"{titulo_doc} > {seccion}"
            chunks.append({
                "id": f"{documento['doc']}::seccion::{i:02d}",
                "texto": f"{ruta}\n\n{cuerpo}",
                "metadatos": {
                    "doc": documento["doc"],
                    "titulo_doc": titulo_doc,
                    "seccion": seccion,
                    "hash_doc": hash_doc,
                    "estrategia": "seccion",
                },
            })

    return chunks


if __name__ == "__main__":
    documentos = [
        leer_documento(path)
        for path in sorted(CORPUS.glob("*.md"))
    ]
    chunks_por_documento = {
        documento["doc"]: chunk_por_secciones(documento)
        for documento in documentos
    }

    for doc, chunks in chunks_por_documento.items():
        print(f"--- {doc} ---")
        for i, chunk in enumerate(chunks, start=1):
            print(f"--- Chunk {i} ---")
            print(chunk["texto"])

        assert len(chunks) == 6
        assert all(chunk["texto"].strip() for chunk in chunks)

    ids = [
        chunk["id"]
        for chunks in chunks_por_documento.values()
        for chunk in chunks
    ]
    assert len(ids) == 18
    assert len(set(ids)) == 18
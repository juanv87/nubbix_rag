# Ingesta de chunks y indexación en Chroma

Este módulo toma los documentos Markdown, genera sus chunks y sus embeddings, y reemplaza el índice persistente de Chroma con una colección nueva.

## Flujo principal

1. Carga la variable `OPENAI_API_KEY` desde `.env`.
2. Recorre los documentos Markdown del corpus y los convierte en documentos con `leer_documento`.
3. Genera los chunks por sección con `chunk_por_secciones`.
4. Extrae IDs, textos y metadatos.
5. Llama a OpenAI para generar un embedding por chunk.
6. Elimina la colección persistida anterior, si existe.
7. Crea una colección nueva y hace `upsert` de los chunks.

## Embeddings

`embeddear_openai(textos, modelo="text-embedding-3-small", tamanio_lote=256)`:

- divide los textos en lotes;
- solicita embeddings al API de OpenAI;
- ordena las respuestas por `index`, porque el orden recibido no debe asumirse;
- acumula los tokens de entrada reportados por la API;
- devuelve una matriz NumPy `n x dimensiones` y el total de tokens.

El modelo usado es `text-embedding-3-small`. La matriz se convierte a `float32` y posteriormente a listas para enviarla a Chroma.

En una colección propia de embeddings externos, el cliente y la consulta deben usar el mismo modelo. La dimensión conocida en este proyecto es 1536.

## Colección de Chroma

La ruta persistente es `data/chroma`. La colección se llama `nubbix_seccion`.

Al crearla se configura:

- `configuration={"hnsw": {"space": "cosine"}}`: la búsqueda usa distancia coseno;
- `embedding_function=None`: Chroma no genera embeddings propios;
- `metadata={"modelo": "text-embedding-3-small", "dimensiones": 1536}`: documenta qué embeddings contiene la colección.

## Reconstrucción desde cero

Antes de crear la colección, el programa comprueba `list_collections()`. Si `nubbix_seccion` ya existe, la elimina con `delete_collection()`.

Después crea una colección nueva y usa `upsert` con:

- `ids`;
- `embeddings`;
- `documents`;
- `metadatas`.

Este proceso reconstruye el índice y evita que sobrevivan chunks antiguos cuando una sección desaparece o cambia el corpus.

## Separación de responsabilidades

- `chunking.py` decide qué texto representa cada unidad y qué metadatos conserva.
- `ingest.py` convierte esas unidades en vectores y las persiste.
- Chroma almacena el índice; OpenAI genera embeddings.

## Puntos para explicar

- `get_or_create_collection + upsert` no garantiza una reconstrucción limpia: puede conservar registros que ya no existen.
- Por eso este flujo elimina y recrea la colección antes de cargar el corpus.
- `embedding_function=None` es necesario para no mezclar vectores propios con embeddings generados por Chroma.
- Las consultas futuras deben usar `text-embedding-3-small`, el mismo modelo usado al indexar.
- Los metadatos de colección sirven para registrar el modelo y la dimensión; no reemplazan los metadatos de cada chunk.

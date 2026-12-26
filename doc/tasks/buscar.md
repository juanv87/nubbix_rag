# Búsqueda vectorial

`src/buscar.py` abre el índice persistente de Chroma y busca chunks similares a una pregunta, sin ejecutar la ingesta.

## Flujo

1. Abre `data/chroma` con un nuevo `PersistentClient`.
2. Obtiene `nubbix_seccion` con `get_collection`; no crea ni reindexa.
3. Lee `coleccion.metadata["modelo"]`.
4. Reutiliza `embeddear_openai` desde `ingest.ingest` para generar el embedding de la pregunta con ese modelo.
5. Consulta Chroma con `query_embeddings`, `n_results` e `include=["documents", "metadatas", "distances"]`.
6. Convierte el primer resultado de la lista por consulta y transforma distancia coseno en similitud con `1 - distancia`.

## Resultado

Cada elemento devuelto tiene `id`, `texto`, `metadatos` y `similitud`.

## Importación entre carpetas hermanas

`src/` e `ingest/` no son paquetes hijos uno del otro. Al ejecutar [buscar.py](../../src/buscar.py), se agrega la raíz del proyecto a `sys.path` y se importa `ingest.ingest`.

Además, [ingest.py](../../ingest/ingest.py) admite tanto el import relativo (`.chunking`) como el import directo (`chunking`) para funcionar como paquete y al ejecutarlo como script.

## Verificación

La pregunta «¿cuántos días de vacaciones tengo?» devuelve como top-1:

`hr_policies::seccion::01`


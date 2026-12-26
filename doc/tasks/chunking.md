# Chunking por secciones

Este módulo convierte los documentos Markdown del corpus en unidades indexables. Usa una estrategia de chunking por estructura: cada encabezado `##` inicia una sección y esa sección se guarda como un chunk.

## Flujo principal

1. `leer_documento(path)` abre el archivo como UTF-8, obtiene su título desde el encabezado `# ` y devuelve `doc`, `titulo_doc` y `texto`.
2. `chunk_por_secciones(documento)` busca con una expresión regular todos los encabezados `##`.
3. Para cada sección calcula el texto hasta el siguiente encabezado `##`.
4. Construye un texto de chunk que incluye la ruta `titulo_doc > seccion` y el cuerpo.
5. Devuelve un diccionario con `id`, `texto` y `metadatos`.

## Resultado de cada chunk

```text
id
texto
metadatos
  doc
  titulo_doc
  seccion
  hash_doc
  estrategia
```

El ID es determinista: `{doc}::seccion::{numero}`. Por ejemplo, `hr_policies::seccion::01`. Esto permite reconstruir la identidad del chunk y reemplazarlo sin usar IDs aleatorios.

`texto` contiene la ruta del encabezado seguida del cuerpo. La ruta aporta contexto para que el chunk siga siendo comprensible al recuperarlo.

`hash_doc` es el SHA-256 completo del texto del documento. Se calcula una vez por documento y acompaña a todos sus chunks. Permite detectar cambios en el documento al comparar valores.

## Validaciones del bloque principal

Al ejecutar `chunking.py`:

- procesa los documentos Markdown del corpus;
- imprime los chunks generados;
- espera seis chunks por documento;
- verifica que el texto de cada chunk no esté vacío;
- verifica que existan 18 chunks en total;
- verifica que los 18 IDs sean únicos.

## Puntos para explicar

- El límite natural es la estructura Markdown, no un número fijo de caracteres.
- Una sección completa se preserva; no se corta por dentro.
- Los metadatos no forman parte del texto concatenado del chunk, pero permiten identificar origen y filtrar o actualizar.
- La estrategia queda registrada como `seccion` en los metadatos.
- Esta estrategia depende de que los documentos tengan encabezados `##` consistentes.


# Progreso del proyecto

Seguimiento basado en la guía de desarrollo (`docs/L0/05-guia-para-el-desarrollo-del-proyecto.md`).
Leyenda: `[x]` hecho · `[~]` en curso · `[ ]` pendiente.

## Paso 0 — Antes de escribir código

- [x] Leer los tres documentos del corpus (`data/corpus/`) y anotar cómo están estructurados (encabezados, listas, tablas, largo de secciones).
- [x] Leer la consigna completa (`docs/L0/01` a `04`).
- [x] Separar funcionalidades obligatorias de bonus / extra credits.
- [x] Crear la estructura de carpetas (`ingest/`, `src/`, `evals/`, `data/`, `prompts/`).
- [x] Configurar `.gitignore` (índice persistido, credenciales, dependencias) y hacer el commit inicial.
- [x] Definir los metadatos de cada chunk (documento, sección, estrategia).

## Paso 1 — Flujo mínimo de punta a punta

Material: L1 (embeddings), L2 (chunking), L3 (vector stores).

- [x] Ingesta con **una** estrategia de chunking.
- [x] Generar embeddings e indexar en la vector DB (mismo modelo para indexar y para consultar).
- [x] Consulta con búsqueda vectorial.
- [x] Respuesta con citas a chunks reales (prompt versionado en YAML).
- [x] Ingesta y consulta como procesos separados (la consulta no re-indexa).

## Paso 2 — Revisar chunks a ojo

- [ ] Leer ~20 chunks: cortes a mitad de lista, secciones sin encabezado, chunks demasiado cortos.

## Paso 3 — Golden dataset (empezar temprano)

- [ ] Ir anotando preguntas y sus chunks esperados mientras se lee el corpus.
- [ ] Incluir preguntas difíciles: sinónimos, que cruzan documentos, distractores cercanos.

## Paso 4 — Ampliar y medir

Material: L3 (búsqueda híbrida), L4 (técnicas de query), L5 (evaluación).

- [ ] Búsqueda léxica.
- [ ] Fusión híbrida (RRF o suma ponderada), documentando parámetros.
- [ ] Segunda estrategia de chunking, seleccionable por parámetro.
- [ ] Métricas de retrieval (precision, recall, hit rate, MRR) con el mismo dataset y top_k.
- [ ] Evaluación de generación (groundedness / faithfulness) separada de la de retrieval.
- [ ] Tabla comparativa de chunking con decisión explícita y trade-offs.

## Paso 5 — Cierre

- [ ] Borrar el índice y correr la ingesta desde cero (idealmente desde un clon nuevo).
- [ ] Verificar que el JSON de salida sea consumible sin transformaciones.
- [ ] Confirmar que los números del README coinciden con el runner.
- [ ] Revisar que no haya credenciales expuestas.
- [ ] README completo: instalación, ejecución, modelo y dimensiones, limitaciones conocidas, prompts de IA usados.

## Notas

<!-- Decisiones, dudas y hallazgos, con fecha. -->

En la documentación del corpus hay algunos puntos que no aclaran detalles, por ejemplo, cual es la medicina prepaga y los cursos de que plataforma. Seguramente existan preguntas referidas a eso y el sistema no debería inventar.

Esquema de campos de metadata:

- doc → citar, filtrar
- titulo_doc → citar
- seccion → citar, evaluar
- hash_doc (hash del contenido del archivo) → actualizar el índice

### 25/12

Pregunta: "me caso el mes que viene, ¿me dan días?" la busqueda acertó por muy poco 0,431 contra 0,417:

```raw
  hr_policies::seccion::01 0.43117570877075195 Licencias y Vacaciones
  hr_policies::seccion::05 0.41670525074005127 Feriados y Días No Laborables
  finance_processes::seccion::03 0.3937338590621948 Fechas y Proceso de Cobro de Haberes
  hr_policies::seccion::03 0.38709717988967896 Licencias por Enfermedad y Ausentismo
  hr_policies::seccion::04 0.3856357932090759 Cumpleaños y Reconocimientos
```

Se agrega al golden.
¿Por qué pasa? El chunk de "Licencias y Vacaciones" mezcla varios temas: vacaciones anuales, nacimiento, matrimonio, fallecimiento y días por estudio. Su embedding queda como un promedio de todos esos temas, y "matrimonio" es apenas una línea entre seis, así que su señal se diluye. Es el trade-off clásico del chunking por sección: mantiene el contexto, pero en las secciones con varios temas las preguntas puntuales pierden fuerza.

---

Faltan generar 2 chunks. Producir 20 o más, tengo 18. Con tamaño fijo y overlap sobre el corpus.

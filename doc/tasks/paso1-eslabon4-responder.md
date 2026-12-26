# Paso 1 · Eslabón 4 — Respuesta con citas

**Archivo:** `src/responder.py` · **Modelo:** `gpt-4o-mini` · **Prompt:** `prompts/generacion.yaml` v1.0

## Flujo

1. `buscar(pregunta, k)` trae los top-k chunks (abre la colección, no re-indexa).
2. `armar_contexto` arma un bloque por chunk que empieza con `[id]`.
3. Se llama al LLM con el `system` y el `user` del YAML, con `temperature` tomada del YAML.
4. `extraer_citas` saca los ids entre corchetes de la respuesta. Soporta `[a]` y `[a, b]`, sin repetir.
5. `chunks_related` se arma solo con los ids citados que además estaban entre los recuperados. Un id que no estaba se descarta y se avisa por stderr (cita inventada).

## Contrato de salida

`{user_question, system_answer, chunks_related}`. Cada chunk lleva `chunk_id`, `source` (`<doc>.md`), `section`, `content`, `score` (similitud coseno).

## Decisiones

- **`chunks_related` = citados, no recuperados.** La consigna pide los chunks *usados* para responder (`docs/L0/01:30`).
- **Se reusa el cliente OpenAI de `ingest/ingest.py`**, que ya carga el `.env`.
- **`from src.buscar import buscar`** (y no `from buscar import`): funciona tanto al correr el script como al importarlo desde `evals/runner.py`.

## Verificación (2026-12-25)

- `extraer_citas`: assert con citas simples, agrupadas con coma y punto y coma, y repetidas.
- "¿cuántos días de vacaciones tengo?" → 14 días, cita `hr_policies::seccion::01` (score 0.5481). JSON válido.
- "¿cuál es la prepaga que nos dan?" → **no rechazó**: respondió la cobertura (100% / 50%) citando `hr_policies::seccion::06`. La respuesta está sostenida por el chunk, pero no responde lo que se preguntó y no usa la frase de rechazo.

## Prompt v1.1 (2026-12-26): respuestas parciales

Decisión: permitir respuestas parciales. Si falta el dato puntual, la respuesta **empieza** con la frase de rechazo y después da la información relacionada con sus citas. El runner detecta el rechazo como substring (`rechazo in system_answer`).

- Primer intento (solo la regla de respuesta parcial): la prepaga siguió sin rechazo. El modelo consideraba que "cobertura al 100%" respondía la pregunta.
- Segundo intento: la regla 5 le pide identificar qué dato concreto pide la pregunta y verificar que figure escrito, con un ejemplo genérico (banco de depósito de sueldos; "banco" no aparece en el corpus, para no sesgar hacia una pregunta del golden).

| Pregunta | ¿Rechazo? | Cita |
|---|---|---|
| ¿cuál es la prepaga que nos dan? | Sí, más la cobertura | `hr_policies::seccion::06` |
| ¿cuántos días de vacaciones tengo? | No (14 días) | `hr_policies::seccion::01` |
| ¿la empresa tiene estacionamiento para autos? | Sí, solo la frase | — |
| me caso el mes que viene, ¿me dan días? | No (10 días) | `hr_policies::seccion::01` |

Limitación: el modelo no siempre nombra qué dato falta (dice "la información relacionada indica…"). Son 4 preguntas a mano; la medición real es con el runner.

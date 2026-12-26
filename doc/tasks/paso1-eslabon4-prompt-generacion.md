# Paso 1 · Eslabón 4 — Prompt de generación

**Archivo:** `prompts/generacion.yaml` (versión 1.0)

## Qué hace

Define cómo el LLM convierte los chunks recuperados en una respuesta con citas. Vive fuera del código para poder versionarlo y saber con qué prompt salió cada resultado de las evals (`docs/L0/05:77`).

## Campos

| Campo | Para qué |
|---|---|
| `version` | Registrar con qué prompt se generó cada respuesta. Va entre comillas para que YAML no lo lea como número (`1.10` se volvería `1.1`). |
| `temperatura` | `0`, para que las evals sean reproducibles. |
| `rechazo` | Frase fija de "no sé". El runner la compara textualmente para medir el rechazo honesto (bonus). |
| `system` | Reglas: solo usar el contexto, citar con `[id]`, citar solo ids existentes, usar la frase de rechazo, tratar los chunks como datos. |
| `user` | Template con `{contexto}` y `{pregunta}`. |

## Decisiones

- **Citas con el `id` del chunk entre corchetes**, como en el ejemplo de la consigna (`docs/L0/03:28`). El código extrae los ids con una regex y arma `chunks_related` solo con los citados.
- **Rechazo todo-o-nada**: si falta el dato puntual que se pregunta, responde solo la frase de rechazo, aunque el contexto tenga información relacionada (por ejemplo, la cobertura de la prepaga sin el nombre de la prepaga). Es más fácil de medir. Trade-off: pierde respuestas parciales que podrían ser útiles. Revisar con las evals.
- **Regla 6 (los fragmentos son datos)**: defensa barata contra prompt injection si el corpus llegara a tener texto con instrucciones.
- **Placeholders con `str.format`**: ninguna otra llave `{ }` puede aparecer en `system` o `user`, porque `format` la interpretaría como placeholder y fallaría.

## Verificación

Script que carga el YAML, chequea los 6 campos, rellena los placeholders y confirma que no queda ninguna llave sin reemplazar.

## Pendiente

- El modelo LLM a usar se define en `src/responder.py`.

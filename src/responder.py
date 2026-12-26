import argparse
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ingest.ingest import cliente  # mismo cliente OpenAI (y .env) que la ingesta
from src.buscar import buscar

MODELO_LLM = "gpt-4o-mini"
PROMPT_PATH = ROOT / "prompts" / "generacion.yaml"
CITA = re.compile(r"\[([^\[\]]+)\]")  # texto entre corchetes: [id] o [id1, id2]


def cargar_prompt(path=PROMPT_PATH):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def armar_contexto(chunks):
    """Cada chunk como un bloque que empieza con su [id], para que el LLM sepa qué citar."""
    return "\n\n".join(f"[{c['id']}]\n{c['texto']}" for c in chunks)


def extraer_citas(respuesta):
    """Ids citados en la respuesta, sin repetir y en orden de aparición."""
    ids = (
        parte.strip()
        for grupo in CITA.findall(respuesta)
        for parte in re.split(r"[,;]", grupo)
    )
    return list(dict.fromkeys(i for i in ids if i))


def responder(pregunta, k=5):
    prompt = cargar_prompt()
    chunks = buscar(pregunta, k)

    completion = cliente.chat.completions.create(
        model=MODELO_LLM,
        temperature=prompt["temperatura"],
        messages=[
            {"role": "system", "content": prompt["system"].format(rechazo=prompt["rechazo"])},
            {"role": "user", "content": prompt["user"].format(
                contexto=armar_contexto(chunks), pregunta=pregunta)},
        ],
    )
    respuesta = completion.choices[0].message.content.strip()

    recuperados = {c["id"]: c for c in chunks}
    citados = extraer_citas(respuesta)
    inventados = [i for i in citados if i not in recuperados]
    if inventados:
        # Un id que no estaba en el contexto no puede sostener la respuesta: se descarta.
        print(f"AVISO: citas descartadas (no estaban entre los recuperados): {inventados}",
              file=sys.stderr)

    return {
        "user_question": pregunta,
        "system_answer": respuesta,
        "chunks_related": [
            {
                "chunk_id": i,
                "source": f"{recuperados[i]['metadatos']['doc']}.md",
                "section": recuperados[i]["metadatos"]["seccion"],
                "content": recuperados[i]["texto"],
                "score": round(recuperados[i]["similitud"], 4),
            }
            for i in citados
            if i in recuperados
        ],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("pregunta")
    parser.add_argument("-k", type=int, default=5)
    args = parser.parse_args()
    print(json.dumps(responder(args.pregunta, args.k), ensure_ascii=False, indent=2))

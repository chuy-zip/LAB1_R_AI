"""
Provider de moderación.
Expone POST /moderate en 0.0.0.0:<puerto> para que cualquier compañero
en la misma red (ej. hotspot del teléfono) pueda consumirlo.

Uso:
    python server.py --port 8000
"""

import argparse
import re
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import uvicorn

app = FastAPI(title="Moderation Provider")

# --- "Reglas" de clasificación (lista de palabras no permitidas) ---
# Ajustar/agregar palabras según lo que se desea bloquear
BLOCKED_KEYWORDS = [
    "spam",
    "hack"
]

# Confidence hardcodeado según el caso
CONFIDENCE_BLOCKED = 0.87
CONFIDENCE_ALLOWED = 0.95


def classify(text: str):
    """Devuelve (verdict, confidence, reason) según reglas simples de keywords."""
    text_lower = text.lower()
    for word in BLOCKED_KEYWORDS:
        # \b para no matchear substrings dentro de otras palabras
        if re.search(rf"\b{re.escape(word)}\b", text_lower):
            return "blocked", CONFIDENCE_BLOCKED, f"Se detectó la palabra prohibida: '{word}'"
    return "allowed", CONFIDENCE_ALLOWED, "No se encontraron palabras prohibidas"


@app.post("/moderate")
async def moderate(request: Request):
    # Parseamos el body manualmente para poder controlar el error 400
    try:
        body = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"error": "text is required"})

    text = body.get("text") if isinstance(body, dict) else None

    if not text or not isinstance(text, str) or text.strip() == "":
        return JSONResponse(status_code=400, content={"error": "text is required"})

    try:
        verdict, confidence, reason = classify(text)
        return JSONResponse(
            status_code=200,
            content={
                "verdict": verdict,
                "confidence": confidence,
                "reason": reason,
            },
        )
    except Exception as e:
        # Cualquier fallo interno inesperado -> 500
        return JSONResponse(status_code=500, content={"error": str(e)})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Moderation provider server")
    parser.add_argument("--port", type=int, default=8000, help="Puerto donde escuchar")
    args = parser.parse_args()

    print(f"Servidor escuchando en 0.0.0.0:{args.port}")
    # host 0.0.0.0 obligatorio: así acepta conexiones de otras laptops en la red
    uvicorn.run(app, host="0.0.0.0", port=args.port)
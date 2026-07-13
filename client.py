"""
Cliente (consumer) de moderación.
Hace POST /moderate hacia el IP:puerto del provider de un compañero.

Uso:
    python client.py --host 192.168.1.23 --port 8000 --text "hola mundo"
"""

import argparse
import requests
from requests.exceptions import ConnectionError, Timeout, RequestException

TIMEOUT_SECONDS = 5


def moderate_text(host: str, port: int, text: str):
    url = f"http://{host}:{port}/moderate"
    payload = {"text": text}

    try:
        response = requests.post(url, json=payload, timeout=TIMEOUT_SECONDS)
    except Timeout:
        print(f"Error: el provider en {host}:{port} no respondió a tiempo (timeout de {TIMEOUT_SECONDS}s)")
        return
    except ConnectionError:
        print(f"Error: Provider no disponible en {host}:{port}")
        return
    except RequestException as e:
        print(f"Error de conexión: {e}")
        return

    # --- Manejo de códigos de respuesta ---
    if response.status_code == 200:
        data = response.json()
        verdict = data.get("verdict", "").upper()
        confidence = data.get("confidence")
        reason = data.get("reason")
        print(f"Verdict: {verdict} | Confidence: {confidence} | Reason: {reason}")

    elif response.status_code == 400:
        try:
            data = response.json()
            print(f"Error: {data.get('error', 'Bad request')}")
        except ValueError:
            print("Error: Bad request (400)")

    elif response.status_code == 500:
        try:
            data = response.json()
            print(f"Error del servidor: {data.get('error', 'Internal server error')}")
        except ValueError:
            print("Error del servidor: Internal server error (500)")

    else:
        print(f"Respuesta inesperada del servidor: {response.status_code} - {response.text}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Moderation consumer client")
    parser.add_argument("--host", required=True, help="IP del provider (compañero)")
    parser.add_argument("--port", type=int, required=True, help="Puerto del provider")
    parser.add_argument("--text", required=True, help="Texto a moderar")
    args = parser.parse_args()

    moderate_text(args.host, args.port, args.text)
import os, httpx
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, PlainTextResponse
from starlette.middleware.cors import CORSMiddleware

AGENT_ENDPOINT = os.getenv("AGENT_ENDPOINT")  # np. https://abc123.ondigitalocean.app
AGENT_KEY = os.getenv("AGENT_ACCESS_KEY")     # z Endpoint Access Keys
FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN")  # np. https://twoj-static-site.ondigitalocean.app (opcjonalnie)

app = FastAPI(title="DO Agent Proxy", version="1.0.0")

# (Opcjonalnie) CORS — gdy testujesz na oddzielnej domenie bez wewnętrznego routingu
if FRONTEND_ORIGIN:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[FRONTEND_ORIGIN],
        allow_credentials=False,
        allow_methods=["POST", "OPTIONS"],
        allow_headers=["*"],
    )

@app.get("/healthz")
def healthz():
    ok = bool(AGENT_ENDPOINT and AGENT_KEY)
    return {"ok": ok, "has_endpoint": bool(AGENT_ENDPOINT), "has_key": bool(AGENT_KEY)}

@app.post("/proxy/chat")
async def proxy_chat(req: Request):
    if not AGENT_ENDPOINT or not AGENT_KEY:
        return JSONResponse({"error": "Brak konfiguracji AGENT_ENDPOINT lub AGENT_ACCESS_KEY"}, status_code=500)

    try:
        body = await req.json()
    except Exception:
        return JSONResponse({"error": "Nieprawidłowe JSON"}, status_code=400)

    q = (body.get("q") or "").strip()
    if not q:
        return JSONResponse({"error": "Brak pytania"}, status_code=400)

    url = f"{AGENT_ENDPOINT.rstrip('/')}/api/v1/chat/completions"
    payload = {
        "messages": [{"role": "user", "content": q}],
        "stream": False,
    }
    headers = {"Authorization": f"Bearer {AGENT_KEY}", "Content-Type": "application/json"}

    try:
        async with httpx.AsyncClient(timeout=60) as client:
            r = await client.post(url, json=payload, headers=headers)
            r.raise_for_status()
            data = r.json()
    except httpx.HTTPStatusError as e:
        try:
            err_json = e.response.json()
        except Exception:
            err_json = {"error": e.response.text}
        return JSONResponse({"error": "Błąd z endpointu agenta", "details": err_json}, status_code=e.response.status_code)
    except Exception as e:
        return JSONResponse({"error": f"Błąd sieci/serwera: {e}"}, status_code=502)

    try:
        answer = data["choices"][0]["message"]["content"]
    except Exception:
        # jeżeli schema jest inna, zwróć całość do debugowania
        return JSONResponse({"error": "Nieoczekiwany format odpowiedzi", "raw": data}, status_code=500)

    return {"answer": answer}

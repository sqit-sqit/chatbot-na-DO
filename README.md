# DO AI Sandbox (Private)

Dwu‑komponentowe demo na DigitalOcean App Platform:
- **test-site/** – statyczna strona z prostym UI (bez iframe)
- **proxy/** – FastAPI proxy do prywatnego agenta (DO Agents) z użyciem **Agent Access Key**

## Szybki start

1. W panelu **DigitalOcean Agents**:
   - Utwórz **Endpoint Access Key**.
   - Skopiuj **Endpoint URL** (np. `https://abc123.ondigitalocean.app`).
   - Upewnij się, że agent ma **Private** endpoint.

2. W **App Platform → Create App**:
   - Dodaj **Static Site** wskazując folder `test-site/`.
   - Dodaj **Web Service** wskazując folder `proxy/`.
   - Komenda startowa (Run command) dla serwisu:
     ```
     uvicorn app:app --host 0.0.0.0 --port ${PORT}
     ```

3. Zmienne środowiskowe (komponent **proxy**):
   - `AGENT_ENDPOINT` = URL Twojego endpointu agenta (bez `/api/v1`).
   - `AGENT_ACCESS_KEY` = wartość Endpoint Access Key.
   - (Opcjonalnie) `FRONTEND_ORIGIN` = pełny origin testowej strony, jeśli NIE używasz wewnętrznego routingu (np. `https://twoj-static-site.ondigitalocean.app`).

4. Routing (zalecane):
   - Skonfiguruj w App Platform regułę, aby ścieżki `/**` trafiały do `test-site`,
     a `^/proxy/.*` były kierowane do komponentu `proxy`.
   - Dzięki temu front może wołać względny adres `/proxy/chat` (brak CORS).

5. Test:
   - Otwórz adres testowej strony i wyślij pytanie.
   - Endpoint zdrowia: `GET /proxy/healthz`.

## Notatki

- Klucz i endpoint są **wyłącznie** w backendzie.
- Jeśli chcesz streaming tokenów (SSE), dopisz endpoint streamujący w `proxy/app.py`.
- W produkcji rozważ rate‑limit i dodatkowe sprawdzanie origin/referer.

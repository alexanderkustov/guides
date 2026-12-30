"""Two transport adapters, one plain-text completion contract."""
from dataclasses import dataclass
import json
import os
from urllib.parse import urlsplit
from urllib.request import Request, build_opener, ProxyHandler, HTTPRedirectHandler


class ModelError(Exception):
    pass


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ModelError("Redirect refused; check the configured endpoint.")


@dataclass(frozen=True)
class Model:
    api: str
    model: str
    endpoint: str
    allow_hosted: bool = False

    def complete(self, system: str, user: str) -> str:
        url = urlsplit(self.endpoint)
        loopback = url.hostname in {"127.0.0.1", "localhost", "::1"}
        if url.username or url.password or not url.hostname:
            raise ModelError("Use a valid URL without embedded credentials.")
        if not loopback and not (self.allow_hosted and url.scheme == "https"):
            raise ModelError("Non-local calls need explicit --allow-hosted and HTTPS.")
        if url.scheme not in {"http", "https"}:
            raise ModelError("HTTP(S) endpoints only.")
        messages = [{"role": "system", "content": system},
                    {"role": "user", "content": user}]
        headers = {"Content-Type": "application/json"}
        payload = {"model": self.model, "messages": messages, "stream": False}
        if self.api == "ollama":
            payload["options"] = {"temperature": 0}
        elif self.api == "compatible":
            payload["temperature"] = 0
        else:
            raise ModelError("Unknown API.")
        if not loopback:
            key = os.environ.get("AI_API_KEY")
            if not key:
                raise ModelError("Set AI_API_KEY for hosted evaluation.")
            headers["Authorization"] = "Bearer " + key
        # Disable environment proxies and redirects: never silently route local
        # notes elsewhere. Do not log headers or server error bodies.
        client = build_opener(ProxyHandler({}), NoRedirect())
        req = Request(self.endpoint, data=json.dumps(payload).encode(),
                      headers=headers, method="POST")
        try:
            with client.open(req, timeout=90) as resp:
                raw = json.loads(resp.read(1_000_000))
            content = (raw["message"]["content"] if self.api == "ollama"
                       else raw["choices"][0]["message"]["content"])
            if not isinstance(content, str):
                raise ValueError("Not text")
            return content
        except ModelError:
            raise
        except Exception as exc:
            raise ModelError(f"Model request failed ({type(exc).__name__}).") from None

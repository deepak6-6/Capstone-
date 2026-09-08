from __future__ import annotations

from typing import Optional, Tuple


DEFAULT_MODEL = "llama3:8b"


def chat_with_ollama(
    prompt: str,
    *,
    system_prompt: Optional[str] = None,
    model: str = DEFAULT_MODEL,
    temperature: float = 0,
) -> Tuple[Optional[str], Optional[str]]:
    try:
        import ollama
    except Exception as exc:  # pragma: no cover
        return None, f"Ollama import failed: {exc}"

    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})

    try:
        response = ollama.chat(
            model=model,
            messages=messages,
            options={"temperature": temperature},
        )
    except Exception as exc:  # pragma: no cover
        return None, f"Ollama request failed: {exc}"

    content = response.get("message", {}).get("content")
    return (str(content).strip() if content else None), None

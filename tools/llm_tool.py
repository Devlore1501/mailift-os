"""Chiamata a Claude che deve restituire dati strutturati tramite un tool.

I modelli recenti (Claude Opus 5.5, Sonnet 5.5, Fable 5.1/5.2) rifiutano
tool_choice {"type": "tool"} e {"type": "any"} con un errore 400. Qui usiamo
tool_choice "auto" con un'istruzione esplicita che nomina il tool e, se il
modello risponde senza chiamarlo, un secondo tentativo che lo richiede di nuovo.
Funziona allo stesso modo anche sui modelli piu' vecchi.
"""
from __future__ import annotations

from typing import Any

# Opus 5.5 ragiona sempre: lasciamo spazio al ragionamento oltre all'output del tool.
MIN_MAX_TOKENS = 8000
MAX_ATTEMPTS = 2


def _instruction(tool_name: str) -> str:
    return (
        f"Rispondi esclusivamente chiamando il tool {tool_name}, una sola volta, "
        "con tutti i dati richiesti. Non scrivere testo fuori dal tool."
    )


def call_tool(
    client: Any,
    *,
    model: str,
    tool: dict,
    messages: list[dict],
    max_tokens: int = 16000,
    system: str | None = None,
) -> dict:
    """Esegue la richiesta e ritorna l'input del tool chiamato dal modello."""
    name = tool["name"]
    sys_text = f"{system}\n\n{_instruction(name)}" if system else _instruction(name)
    convo = list(messages)
    last_stop = None

    for _ in range(MAX_ATTEMPTS):
        msg = client.messages.create(
            model=model,
            max_tokens=max(max_tokens, MIN_MAX_TOKENS),
            system=sys_text,
            tools=[tool],
            tool_choice={"type": "auto", "disable_parallel_tool_use": True},
            messages=convo,
        )
        last_stop = msg.stop_reason
        for block in msg.content:
            if getattr(block, "type", None) == "tool_use" and block.name == name:
                return dict(block.input)
        if msg.stop_reason in ("max_tokens", "refusal"):
            break
        # Nessuna chiamata al tool: riproponiamo la richiesta in modo esplicito.
        if msg.content:
            convo = convo + [{"role": "assistant", "content": msg.content}]
        convo = convo + [
            {"role": "user", "content": f"Non hai chiamato il tool. {_instruction(name)}"},
        ]

    raise RuntimeError(f"Il modello non ha invocato il tool {name}. Stop reason: {last_stop}")

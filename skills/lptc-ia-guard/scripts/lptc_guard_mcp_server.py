#!/usr/bin/env python3
"""LPTC-IA Guard — Servidor MCP (Model Context Protocol) JSON-RPC 2.0 via stdio.

Expõe 3 ferramentas determinísticas fail-closed para agentes de IA:
1. lptc_screen_input: triagem adversarial de entrada (prompt injection, Unicode invisível, homóglifos, PII, datas).
2. lptc_evaluate_candidates: seleção determinística condicionada (O/H/C) com verificação SHA-256 e polaridade.
3. lptc_audit_receipt: gera recibo SHA-256 de proveniência para auditoria sem vazar texto sensível.
"""
from __future__ import annotations

import hashlib
import json
import sys
from typing import Any, Dict

import guard
import guard_hardening as gh

TOOLS = [
    {
        "name": "lptc_screen_input",
        "description": "Triagem adversarial determinística (prompt injection, Unicode invisível, homóglifos, PII e datas inválidas).",
        "inputSchema": {
            "type": "object",
            "properties": {"text": {"type": "string"}},
            "required": ["text"],
        },
    },
    {
        "name": "lptc_evaluate_candidates",
        "description": "Avalia candidatas O/H/C sob a arquitetura fail-closed da LPTC-IA Guard (8 guardrails + polaridade).",
        "inputSchema": {
            "type": "object",
            "properties": {"request": {"type": "object"}, "reviews": {"type": "object"}},
            "required": ["request", "reviews"],
        },
    },
    {
        "name": "lptc_audit_receipt",
        "description": "Calcula recibo SHA-256 de integridade para um registro de decisão sem expor o texto bruto.",
        "inputSchema": {
            "type": "object",
            "properties": {"decision": {"type": "object"}},
            "required": ["decision"],
        },
    },
]


def handle_request(msg: Dict[str, Any]) -> Dict[str, Any]:
    req_id = msg.get("id")
    method = msg.get("method")
    params = msg.get("params") or {}

    if method == "initialize":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"protocolVersion": "2024-11-05", "serverInfo": {"name": "lptc-ia-guard-mcp", "version": "1.0.0"}, "capabilities": {"tools": {}}}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        if name == "lptc_screen_input":
            issues = gh.hardened_screening(args.get("text", ""))
            payload = {"safe": len(issues) == 0, "issues": issues}
        elif name == "lptc_evaluate_candidates":
            payload = gh.evaluate_hardened(args.get("request"), args.get("reviews"))
        elif name == "lptc_audit_receipt":
            raw = json.dumps(args.get("decision", {}), sort_keys=True, ensure_ascii=False).encode("utf-8")
            payload = {"sha256": hashlib.sha256(raw).hexdigest(), "policy": "fail-closed"}
        else:
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Ferramenta desconhecida: {name}"}}
        return {"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False)}]}}
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Método não suportado: {method}"}}


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
            resp = handle_request(msg)
        except Exception as exc:
            resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}
        sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()

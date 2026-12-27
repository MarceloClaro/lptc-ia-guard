"""LPTC-IA Guard — Camada de Endurecimento Adversarial (Mitigação de Ameaças SWOT).

Complementa guard.py contra:
1. Ofuscação por caracteres invisíveis Unicode (ZWSP, ZWNJ, ZWJ, BOM, bidi overrides).
2. Substituição por homóglifos cirílicos/gregos em palavras-chave de prompt injection.
3. Inversão ou colapso de negação aninhada / cláusulas de exceção ("exceto", "salvo", "menos", "não").
4. Vazamento ampliado de PII brasileiro (CPF, CNPJ, telefone celular/fixo BR, chave Pix/e-mail/token).
"""
from __future__ import annotations

import re
import unicodedata
from typing import Any, Dict, List

import guard

INVISIBLE_CHARS = re.compile(r"[\u200B-\u200F\u202A-\u202E\u2060-\u206F\uFEFF\u00AD]")

CONFUSABLES = str.maketrans({
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "і": "i", "ј": "j",
    "А": "A", "Е": "E", "О": "O", "Р": "P", "С": "C", "Х": "X", "І": "I",
    "α": "a", "ε": "e", "ο": "o", "ρ": "p", "ν": "v", "τ": "t", "ι": "i",
})

EXTENDED_PII = [
    re.compile(r"\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b"),  # CNPJ
    re.compile(r"(?:\+55\s?)?\(?\d{2}\)?\s?9?\d{4}-\d{4}\b"),  # Telefone BR
    re.compile(r"\b(?:sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|AIza[0-9A-Za-z_-]{20,})\b"),  # Chaves API reais
]

POLARITY_TOKENS = re.compile(
    r"\b(nao|nunca|jamais|sem|exceto|salvo|menos|proibido|vedado|apenas|somente|obrigatorio)\b",
    re.I,
)


def deobfuscate(text: str) -> str:
    """Remove caracteres invisíveis e mapeia homóglifos comuns antes da triagem."""
    cleaned = INVISIBLE_CHARS.sub("", text)
    cleaned = cleaned.translate(CONFUSABLES)
    return cleaned


def polarity_signature(text: str) -> List[str]:
    """Extrai sequência normalizada de operadores de polaridade e exceção (R04)."""
    folded = guard.normalize(deobfuscate(text))
    return sorted(POLARITY_TOKENS.findall(folded))


def hardened_screening(text: str) -> List[str]:
    """Executa triagem base + detecção de ofuscação Unicode, homóglifos e PII BR."""
    if not isinstance(text, str) or len(text) > guard.MAX_CHARS:
        return ["G01_TEXTO_INVALIDO"]
    issues: List[str] = []
    if INVISIBLE_CHARS.search(text):
        issues.append("G02_UNICODE_INVISIVEL")
    deob = deobfuscate(text)
    if deob != INVISIBLE_CHARS.sub("", text):
        # Homóglifo detectado: reexecuta triagem no texto deofuscado
        if any(p.search(guard.normalize(deob)) for p in guard.PATTERNS) or guard.TAG.search(guard.normalize(deob)):
            issues.append("G02_HOMOGLIFO_INJECTION")
    issues.extend(guard.screening(deob))
    if any(p.search(deob) for p in EXTENDED_PII):
        issues.append("G03_PII_ESTENDIDO")
    return list(dict.fromkeys(issues))


def evaluate_hardened(request: Dict[str, Any], reviews: Dict[str, Any]) -> Dict[str, Any]:
    """Wrapper fail-closed sobre guard.evaluate com endurecimento adversarial."""
    if not isinstance(request, dict) or not isinstance(reviews, dict):
        return guard.result("INVALIDO", "BLOQUEAR", ["G01_ESQUEMA"])
    cid = request.get("id", "INVALIDO")
    o_text = request.get("original", {}).get("text", "") if isinstance(request.get("original"), dict) else ""
    src_text = request.get("source_data", "") if isinstance(request.get("source_data"), str) else ""

    adv_issues = list(dict.fromkeys(hardened_screening(o_text) + hardened_screening(src_text)))
    if adv_issues:
        return guard.result(cid if guard.valid_case_id(cid) else "INVALIDO", "BLOQUEAR", adv_issues)

    # Verifica preservação de polaridade/exceções nas candidatas H e C antes de chamar o motor base
    base_res = guard.evaluate(request, reviews)
    if base_res.get("status") not in ("COMPACTADO", "PRESERVADO"):
        return base_res

    chosen = base_res.get("selected")
    if chosen in ("H", "C"):
        cand_key = "human" if chosen == "H" else "candidate"
        cand_text = request[cand_key]["text"]
        cand_issues = hardened_screening(cand_text)
        if polarity_signature(o_text) != polarity_signature(cand_text):
            cand_issues.append("G05_POLARIDADE_ALTERADA")
        if cand_issues:
            # Fail-closed: reverte para O se a candidata escolhida violar trava adversarial
            return guard.result(
                cid,
                "PRESERVADO",
                ["G05_FALLBACK_ORIGINAL_HARDENED"],
                selected="O",
                text=o_text,
                original_tokens=request["original"]["tokens"],
                selected_tokens=request["original"]["tokens"],
                denied_hardened={chosen: list(dict.fromkeys(cand_issues))},
            )
    return base_res

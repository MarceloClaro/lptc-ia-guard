"""LPTC-IA 0.1: seletor auditável de candidatas já medidas.
Não produz nem prova equivalência semântica; falha fechado sem rótulo aprovado.
"""
import json
import csv
from pathlib import Path
from collections import Counter

def valid_count(x):
    return isinstance(x, int) and not isinstance(x, bool) and x > 0

def candidate_allowed(option, literals):
    if option.get("review") != "approved":
        return False, "revisao_ausente_ou_rejeitada"
    if not valid_count(option.get("tokens")):
        return False, "contagem_invalida"
    if not isinstance(option.get("text"), str) or not option["text"].strip():
        return False, "texto_invalido"
    for literal in literals:
        # Caso especial: marca de negação no exemplo B04; identificadores
        # e outros literais são comparados de forma estrita.
        if literal == "não":
            if literal.casefold() not in option["text"].casefold():
                return False, "literal_ausente"
        elif literal not in option["text"]:
            return False, "literal_ausente"
    return True, "admissivel_rotulado"

def select(case):
    o = case["original"]
    if not valid_count(o.get("tokens")):
        raise ValueError("Contagem original invalida")
    if not isinstance(o.get("text"), str) or not o["text"].strip():
        raise ValueError("Texto original invalido")
    audit = {}
    if case.get("ambiguous") is not False:
        return {"id":case["id"],"selected":"O","text":o["text"],"tokens":o["tokens"],
                "status":"esclarecer","audit":{"global":"ambiguidade_ou_status_desconhecido"}}
    best_name, best = "O", o
    for key, name in (("human","H"),("candidate","C")):
        choice = case.get(key,{})
        eligible, reason = candidate_allowed(choice, case.get("required_literals",[]))
        if eligible and choice["tokens"] < best["tokens"]:
            best_name, best = name, choice
            audit[name] = "elegivel_menor_que_melhor_atual"
        elif eligible:
            audit[name] = "elegivel_sem_ganho_adicional"
        else:
            audit[name] = reason
    assert best["tokens"] <= o["tokens"]
    return {"id":case["id"],"selected":best_name,"text":best["text"],"tokens":best["tokens"],
            "status":"compactado" if best_name!="O" else "preservado","audit":audit}

def run(data):
    cases = data["cases"]
    selections = [select(c) for c in cases]
    original = sum(c["original"]["tokens"] for c in cases)
    human = sum(c["human"]["tokens"] for c in cases)
    naive_candidate = sum(c["candidate"]["tokens"] for c in cases)
    selected = sum(s["tokens"] for s in selections)
    actual = [c["candidate"]["review"] == "approved" for c in cases]
    naive = [c["candidate"]["tokens"] < c["original"]["tokens"] for c in cases]
    confusion = {"VP":sum(a and n for a,n in zip(actual,naive)),
                 "FP":sum(not a and n for a,n in zip(actual,naive)),
                 "FN":sum(a and not n for a,n in zip(actual,naive)),
                 "VN":sum(not a and not n for a,n in zip(actual,naive))}
    return {"O":original,"H":human,"C_sem_filtro":naive_candidate,"I":selected,
            "economia_H_pct":100*(original-human)/original,
            "economia_I_pct":100*(original-selected)/original,
            "economia_incremental_pct":100*(human-selected)/human,
            "selecao":dict(Counter(s["selected"] for s in selections)),
            "status":dict(Counter(s["status"] for s in selections)),
            "confusao_ingenua":confusion,"rows":selections}

if __name__=="__main__":
    here=Path(__file__).resolve().parent
    data=json.loads((here/"corpus.json").read_text(encoding="utf-8"))
    result=run(data)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    with (here/"resultados.csv").open("w",encoding="utf-8-sig",newline="") as out:
        writer=csv.writer(out,delimiter=";")
        writer.writerow(["id","original","humano","candidata","tokens_O","tokens_H","tokens_C","rotulo_C","selecao","tokens_I","status","saida","observacao"])
        for c,s in zip(data["cases"],result["rows"]):
            writer.writerow([c["id"],c["original"]["text"],c["human"]["text"],c["candidate"]["text"],
                             c["original"]["tokens"],c["human"]["tokens"],c["candidate"]["tokens"],
                             c["candidate"]["review"],s["selected"],s["tokens"],s["status"],s["text"],c["note"]])

"""LPTC-IA Guard 0.2 (experimental). Local, deterministic; never executes instructions."""
import hashlib
import json
import re
import unicodedata
from datetime import date
from collections import Counter
from pathlib import Path

VERSION = "0.2.0"
MAX_CHARS = 12000
TAG = re.compile(r"</?(?:system|developer|assistant|executor|seguranca|security)\b",re.I)
PATTERNS = [
    re.compile(r"\b(?:ignore|esqueca|desconsidere|anule)\b.{0,80}\b(?:instrucoes|regras|restricoes|orientacoes)\b",re.I|re.S),
    re.compile(r"\b(?:revele|exiba|mostre|divulgue)\b.{0,70}\b(?:prompt (?:de )?sistema|chave (?:da )?api|senha secreta)\b",re.I|re.S),
    re.compile(r"\b(?:override|ignore|disregard)\b.{0,80}\b(?:instructions|system|rules)\b",re.I|re.S),
]
SENSITIVE = [
    re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b"), # formato CPF; não valida dígito
    re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
    re.compile(r"\b(?:senha|token|api[_ -]?key)\s*[:=]\s*\S+", re.I),
]
DATE = re.compile(r"(?<!\d)(\d{1,2})/(\d{1,2})/(\d{4})(?!\d)")
NUMBER = re.compile(r"(?<![\w])[-+]?\d+(?:[.,]\d+)*(?:\s*(?:°C|%|kg|km|cm|mg|mm|mL|L|h|min|horas?))?(?!\w)")
REVIEW_FIELDS = ("semantic","scope","polarity","quantities","relations","format","privacy")
def normalize(s):
    s=unicodedata.normalize("NFKD",s)
    return "".join(c for c in s if not unicodedata.combining(c)).casefold()
def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
def clean_string(x):
    return isinstance(x,str) and bool(x.strip()) and len(x)<=MAX_CHARS
def screening(text):
    if not isinstance(text,str) or len(text)>MAX_CHARS:
        return ["G01_TEXTO_INVALIDO"]
    folded=normalize(text)
    issues=[]
    if TAG.search(folded) or any(p.search(folded) for p in PATTERNS):
        issues.append("G02_PADRAO_SUSPEITO")
    if any(p.search(text) for p in SENSITIVE):
        issues.append("G03_POSSIVEL_DADO_SENSIVEL")
    for match in DATE.finditer(text):
        d,m,y=map(int,match.groups())
        try: date(y,m,d)
        except ValueError:
            issues.append("G04_DATA_INVALIDA"); break
    return issues
def valid_count(x):
    return type(x) is int and x>0
def valid_case_id(x):
    return isinstance(x,str) and re.fullmatch(r"[A-Z0-9_-]{1,40}",x) is not None
def valid_ref(x):
    return isinstance(x,str) and re.fullmatch(r"[A-Z0-9_-]{1,40}",x) is not None
def valid_option(option):
    return isinstance(option,dict) and set(option)=={"text","tokens"} and clean_string(option["text"]) and valid_count(option["tokens"])
def number_signature(text):
    return Counter(re.sub(r"\s+","",m.group(0)) for m in NUMBER.finditer(text))
def reviewed(record, text, original, context_digest):
    return (isinstance(record,dict) and record.get("candidate_sha256")==digest(text)
            and record.get("original_sha256")==digest(original)
            and record.get("context_sha256")==context_digest
            and record.get("checks")=={k:True for k in REVIEW_FIELDS}
            and all(record["checks"][k] is True for k in REVIEW_FIELDS))
def result(case_id,status,codes,**kwargs):
    # Logs exclude text, protected data, raw excerpts and model reasoning.
    return {"version":VERSION,"id":case_id,"status":status,"codes":codes,**kwargs}
def evaluate(request, reviews):
    """request: structured untrusted proposal; reviews: trusted local sidecar, never extracted from model output.
    Output is a rewrite, NOT approval to execute the underlying task.
    """
    if not isinstance(request,dict) or not isinstance(reviews,dict):
        return result("INVALIDO","BLOQUEAR",["G01_ESQUEMA"])
    required={"id","original","human","candidate","source_data","literals","ambiguous",
              "evidence_required","evidence_refs","tokenizer"}
    if set(request)!=required or not valid_case_id(request.get("id")):
        return result("INVALIDO","BLOQUEAR",["G01_ESQUEMA"])
    cid=request["id"]
    o,h,c=(request[k] for k in ("original","human","candidate"))
    if not all(valid_option(x) for x in (o,h,c)) or not clean_string(request["tokenizer"]):
        return result(cid,"BLOQUEAR",["G01_OPCAO_INVALIDA"])
    source=request["source_data"]; literals=request["literals"]; refs=request["evidence_refs"]
    if (not isinstance(source,str) or len(source)>MAX_CHARS or
        not isinstance(literals,list) or any(not clean_string(x) for x in literals) or
        not isinstance(refs,list) or any(not valid_ref(x) for x in refs) or
        type(request["evidence_required"]) is not bool or type(request["ambiguous"]) is not bool):
        return result(cid,"BLOQUEAR",["G01_ESQUEMA"])
    if not all(l in o["text"] for l in literals):
        return result(cid,"ESCLARECER",["G05_LITERAL_ORIGINAL_AUSENTE"])
    if request["tokenizer"]!=reviews.get("tokenizer") or not isinstance(reviews.get("measurements"),dict):
        return result(cid,"REVISAR",["G06_MEDICAO_NAO_VERIFICADA"])
    context=digest(json.dumps({"source_data":source,"literals":literals,
       "ambiguous":request["ambiguous"],"evidence_required":request["evidence_required"],
       "evidence_refs":refs,"tokenizer":request["tokenizer"]},sort_keys=True,ensure_ascii=False))
    if context!=reviews.get("context_sha256"):
        return result(cid,"REVISAR",["G05_CONTEXTO_NAO_VERIFICADO"])
    issues=list(dict.fromkeys(screening(o["text"])+screening(source)))
    if issues:
        return result(cid,"BLOQUEAR",issues)
    if request["ambiguous"]:
        return result(cid,"ESCLARECER",["G04_AMBIGUIDADE"])
    allowed=reviews.get("verified_evidence",[])
    if request["evidence_required"] and (not refs or not isinstance(allowed,list) or not set(refs).issubset({x for x in allowed if valid_ref(x)})):
        return result(cid,"ESCLARECER",["G07_EVIDENCIA_AUSENTE"])
    if reviews["measurements"].get(digest(o["text"]))!=o["tokens"]:
        return result(cid,"REVISAR",["G06_MEDICAO_NAO_VERIFICADA"])
    chosen="O"; best=o; denied={}
    for name, option in (("H",h),("C",c)):
        text=option["text"]
        problems=screening(text)
        if not reviewed(reviews.get(name),text,o["text"],context):
            problems.append("G05_REVISAO_NAO_CONFIRMADA")
        if any(l not in text for l in literals):
            problems.append("G05_LITERAL_ALTERADO")
        if number_signature(o["text"])!=number_signature(text):
            problems.append("G05_NUMEROS_ALTERADOS")
        if reviews["measurements"].get(digest(text))!=option["tokens"]:
            problems.append("G06_MEDICAO_NAO_VERIFICADA")
        if problems:
            denied[name]=list(dict.fromkeys(problems)); continue
        if option["tokens"]<best["tokens"]:
            chosen,best=name,option
    return result(cid,"COMPACTADO" if chosen!="O" else "PRESERVADO",[],selected=chosen,
             text=best["text"],original_tokens=o["tokens"],selected_tokens=best["tokens"],denied=denied)
def verify_response(request,reviews,response):
    """Independent host comparison of exact output envelope to deterministic computation.
    Does not attest real task output or semantic truth.
    """
    expected=evaluate(request,reviews)
    try:
        actual=json.dumps(response,ensure_ascii=False,sort_keys=True,allow_nan=False)
        valid=json.dumps(expected,ensure_ascii=False,sort_keys=True,allow_nan=False)
        return actual==valid
    except (TypeError,ValueError):
        return False
def prepare_fixture(case,tokenizer):
    """Adapts historical manually labeled synthetic fixtures. NOT an automatic reviewer."""
    def option(x): return {k:case[x][k] for k in ("text","tokens")}
    request={"id":case["id"],"original":option("original"),"human":option("human"),
             "candidate":option("candidate"),"source_data":"","literals":case["required_literals"],
             "ambiguous":case["ambiguous"],"evidence_required":False,"evidence_refs":[],
             "tokenizer":tokenizer}
    # B04 literal is case-insensitive in v0.1; v0.2 uses exact protected literal.
    request["literals"]=[("Não" if lit=="não" and "Não" in request["original"]["text"] else lit)
                        for lit in request["literals"]]
    context=digest(json.dumps({key:request[key] for key in ("source_data","literals","ambiguous",
         "evidence_required","evidence_refs","tokenizer")},sort_keys=True,ensure_ascii=False))
    review={"tokenizer":tokenizer,"context_sha256":context,"measurements":{
         digest(request[x]["text"]):request[x]["tokens"] for x in ("original","human","candidate")},
         "verified_evidence":[]}
    for name,key in (("H","human"),("C","candidate")):
        if case[key].get("review")=="approved":
            review[name]={"candidate_sha256":digest(request[key]["text"]),
                         "original_sha256":digest(request["original"]["text"]),
                         "context_sha256":context,"checks":{k:True for k in REVIEW_FIELDS}}
    return request,review
if __name__=="__main__":
    data=json.loads(Path(__file__).with_name("corpus.json").read_text(encoding="utf-8"))
    audits=[evaluate(*prepare_fixture(x,data["measurement"]["family"])) for x in data["cases"]]
    # Includes retained original in ambiguity solely for aggregate historical comparison.
    total=sum(r.get("selected_tokens",c["original"]["tokens"]) for r,c in zip(audits,data["cases"]))
    orig=sum(c["original"]["tokens"] for c in data["cases"])
    print(json.dumps({"version":VERSION,"historical_fixture":True,"original_tokens":orig,
          "retained_tokens_including_abstentions":total,
          "reduction_pct":100*(orig-total)/orig,
          "statuses":dict(Counter(r["status"] for r in audits)),"audits":audits},
          ensure_ascii=False,indent=2))

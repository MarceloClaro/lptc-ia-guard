# LPTC-IA Guard — Kit de Oportunidades e Mitigação SWOT

Este pacote operacionaliza as oportunidades e mitiga as fraquezas e ameaças diagnosticadas na revisão por pares da obra **LPTC-IA Guard (384 páginas)**.

## Conteúdo do Kit

1. **Núcleo verificado**: `guard.py`, `lptc_ia.py`, `corpus.json`, `test_guard.py`, `test_lptc_ia.py` (36 testes unitários).
2. **Defesa adversarial (Ameaças)**: `guard_hardening.py` + `test_adversarial_redteam.py` (20 testes Red-Team contra *prompt injection* multilíngue, caracteres invisíveis Unicode, homóglifos cirílicos, quebra de polaridade/exceções e PII brasileiro como CPF/CNPJ/telefone/chaves API).
3. **Protocolo experimental Apêndice D (Fraquezas + Oportunidade de publicação)**: `benchmark_protocol.py` com adaptador multi-tokenizador, cálculo de **Kappa de Cohen**, **teste pareado de Wilcoxon**, **bootstrap 95%** e exportador automático de **tabela LaTeX**.
4. **Integração com Agentes de IA (Oportunidade de ecossistema)**: `lptc_guard_mcp_server.py` (servidor MCP JSON-RPC 2.0 via `stdio`) e `openapi_spec.json` (contrato REST OpenAPI 3.1).

## Comandos rápidos

```bash
# 1. Rodar toda a suíte (36 testes base + 20 testes Red-Team = 56 testes)
python3 -m unittest discover -s . -p "test_*.py" -v

# 2. Executar o protocolo multi-tokenizador no piloto histórico e gerar tabela LaTeX
python3 benchmark_protocol.py --demo-piloto --latex-out tabela_piloto.tex

# 3. Testar o servidor MCP localmente via stdio
echo '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | python3 lptc_guard_mcp_server.py
```

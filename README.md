# LPTC-IA Guard — Português Técnico Controlado para Inteligência Artificial

> **Obra única • Estado da arte (388 páginas A5 frente e verso)** — Da gramática básica do português à matemática aplicada, economia de tokens, defesa adversarial Red-Team e integração com agentes de IA via MCP.

![Preview animado do livro LPTC-IA Guard](assets/livro_lptc_ia_preview.gif)

[![Páginas](https://img.shields.io/badge/Livro-388%20p%C3%A1ginas%20A5%20(frente%20e%20verso)-16324F)](#estrutura-do-repositório)
[![Testes](https://img.shields.io/badge/Testes%20Python-56%2F56%20aprovados%20(0%2C005s)-1B6B6B)](#execução-rápida)
[![Protocolo](https://img.shields.io/badge/Agentes-MCP%20%2B%20OpenAPI%203.1-0B5394)](#servidor-mcp-e-api)

---

## Sobre a obra e a arquitetura

A **LPTC-IA Guard** integra três fundamentos em uma arquitetura determinística *fail-closed* de 6 etapas:

| Fundamentação | Contribuição central |
| --- | --- |
| **ASD-STE100** | Clareza, controle lexical e padronização da linguagem técnica |
| **Guardrails (Sandeco Macedo, 2025, cap. 1 público)** | Separação entre entrada, validação e execução + abstenção diante de incerteza |
| **CSSA / LPTC-IA** | Gramática do português brasileiro, otimização condicionada de tokens e auditoria SHA-256 |

**Princípio central**: nenhuma economia de tokens justifica alterar o significado, os números, a polaridade ou os requisitos de uma instrução.

### Principais recursos incluídos

- **Livro completo (388 páginas A5 frente e verso)**: 12 módulos didáticos com selos `[Básico]` / `[Interm.]` / `[Avançado]`, 128 diagramas TikZ, 126 quadros *Em linguagem simples*, 123 exemplos cotidianos, 36 referências canônicas (linguística, matemática e computação) e **Apêndices A–F** (incluindo formalização matemática PhD, Glossário A–Z de bolso e Práxis Operacional).
- **Skill reutilizável para Agentes de IA (`skills/lptc-ia-guard/`)**: empacota toda a metodologia do livro em formato `SKILL.md` + `references/` + `scripts/` executáveis, validada ponta a ponta em 5 cenários (PII + data inválida, Unicode invisível, *fail-closed* de polaridade, MCP + SHA-256 e protocolo estatístico).
- **Motor Python determinístico + Red-Team (`codigo/`)**: biblioteca padrão Python (sem dependências pesadas), camada `guard_hardening.py` contra *prompt injection* multilíngue, caracteres invisíveis Unicode, homóglifos cirílicos, quebra de polaridade/exceções e PII brasileiro (**56/56 testes aprovados**).
- **Protocolo experimental aberto (`protocolo_campo/` e `codigo/benchmark_protocol.py`)**: planilha duplo-cega para **120 casos estratificados**, instrumento de pré/pós-teste em sala de aula, cálculo de **Kappa de Cohen**, **teste pareado de Wilcoxon**, **bootstrap 95%** e exportador automático de tabela LaTeX.
- **Servidor MCP e OpenAPI 3.1**: `lptc_guard_mcp_server.py` (JSON-RPC 2.0 via `stdio`) e `openapi_spec.json` prontos para agentes de IA.

---

## Skill reutilizável para Agentes de IA

A pasta `skills/lptc-ia-guard/` transforma as habilidades do livro em uma **Agent Skill** pronta para Gemini, OpenCode e ambientes compatíveis com `SKILL.md`:

- **`skills/lptc-ia-guard/SKILL.md`**: fluxo completo das 6 etapas (triagem G1–G4, Perfis H e IA/CSSA, validação semântica G5/G7, seleção condicionada G6 e saída/auditoria G8).
- **`skills/lptc-ia-guard/references/regras_e_rubricas.md`**: consulta rápida das 12 regras (R01–R12), 8 guardrails e rubrica pedagógica de 4 níveis.
- **`skills/lptc-ia-guard/scripts/`**: cópia autônoma dos scripts `guard.py`, `guard_hardening.py`, `benchmark_protocol.py` e `lptc_guard_mcp_server.py`.

Para instalar em outro ambiente compatível, copie a pasta `skills/lptc-ia-guard/` para o diretório `skills/` do seu agente.

---

## Estrutura do repositório

```text
.
├── README.md
├── publicar_github.sh
├── assets/
│   └── livro_lptc_ia_preview.gif
├── skills/
│   └── lptc-ia-guard/
│       ├── SKILL.md
│       ├── references/
│       │   └── regras_e_rubricas.md
│       └── scripts/
│           ├── guard.py
│           ├── guard_hardening.py
│           ├── benchmark_protocol.py
│           └── lptc_guard_mcp_server.py
├── livro/
│   ├── Livro_LPTC_IA_Guard_Obra_Unica_388p_Praxis_Completa_Frente_e_Verso.pdf
│   └── latex/                 # Fonte LaTeX completa (LuaLaTeX / XeLaTeX)
├── codigo/
│   ├── guard.py               # Motor determinístico fail-closed (8 guardrails)
│   ├── guard_hardening.py     # Defesa adversarial (Unicode, homóglifos, polaridade, PII BR)
│   ├── benchmark_protocol.py  # Protocolo Apêndice D (Kappa, Wilcoxon, Bootstrap, LaTeX)
│   ├── lptc_guard_mcp_server.py # Servidor MCP (JSON-RPC 2.0 via stdio)
│   ├── openapi_spec.json      # Contrato REST OpenAPI 3.1
│   ├── test_guard.py          # 24 testes de salvaguardas
│   ├── test_lptc_ia.py        # 12 testes de núcleo
│   └── test_adversarial_redteam.py # 20 testes Red-Team adversariais
└── protocolo_campo/
    └── LPTC_IA_Guard_Protocolo_120_Casos_e_Sala_de_Aula.xlsx
```

---

## Execução rápida

```bash
# 1. Rodar toda a suíte (36 testes base + 20 testes Red-Team = 56/56)
python3 -m unittest discover -s codigo -p "test_*.py" -v

# 2. Rodar o protocolo estatístico no piloto histórico e exportar tabela LaTeX
python3 codigo/benchmark_protocol.py --demo-piloto --latex-out tabela_piloto.tex

# 3. Testar o servidor MCP via stdio
echo '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | python3 codigo/lptc_guard_mcp_server.py
```

---

## Ressalva científica

Os números do piloto histórico (`17,58%` em B01–B12, `165 → 136` tokens; `25,37%` no piloto CSSA) e a suíte de `56/56` testes comprovam o comportamento determinístico do protótipo nos casos programados, mas não substituem a validação empírica externa em campo ($n \ge 120$, avaliação duplo-cega com $\kappa \ge 0{,}80$ e ablação contra compressores neurais), cujo protocolo completo está disponível em `protocolo_campo/`.

## Como citar (ABNT)

LARANJEIRA, Marcelo Claro. **LPTC-IA: Português técnico para inteligência artificial — Da gramática básica à matemática aplicada, economia de tokens e salvaguardas**. Crateús, CE: Edição do Autor, 2026. 388 p. ORCID: 0000-0001-8996-2887.

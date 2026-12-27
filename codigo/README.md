# LPTC-IA Guard 0.2.0

Extensão experimental da LPTC-IA CSSA (Marcelo Claro Laranjeira). Inspiração: MACEDO, Sandeco. Prompts em Ação, vol. 2: Guardrails. 2025. Capítulo 1, p. 8–25 (material público do autor): https://physia.com.br/capitulo1/sandeco_cap_1_guardrails.pdf. Não é produto, código ou norma oficial de Sandeco.

## Execução local
Python 3.9+; biblioteca padrão; nenhum acesso externo, ferramenta ou execução de comandos pelo protótipo.
```
python guard.py > RESULTADOS_V02.json
python -m unittest -v test_guard.py test_lptc_ia.py
```

- PROMPT_LPTC_IA.md: prompt original desta proposta para gerar H e C (não executado automaticamente).
- guard.py: seletor e validação determinística da entrada e da saída da reformulação.
- corpus.json: 12 casos históricos, 36 contagens observadas em 26/12/2026 no tokenizador OpenAI, família GPT-6.x, GPT-5.x, o1, o3; codificação interna não identificada.
- lptc_ia.py e test_lptc_ia.py: versão 0.1 preservada.
- test_guard.py: 24 novos testes; TESTES_V02.txt e RESULTADOS_V02.json: evidências da execução.
- exemplo_request.json e exemplo_review.json: contrato de exemplo, baseado em B01, com medições e revisão histórica (não são assinados).

A proposta gerada por LLM nunca é o envelope de aprovação. O host prepara request, tokenizer e contagens a partir de um componente confiável; o revisor externo envia reviews por canal separado, vinculado ao texto original, ao candidato e ao contexto com SHA-256. Hashes detectam inconsistência, mas **não** autenticam identidade do revisor; em produção exigir autenticação, ACL e integridade do armazenamento. Não aceitar revisão, contagem ou lista de evidências produzida pela entrada não confiável. O método prepare_fixture adapta rótulos históricos atribuídos pelo elaborador; não realiza revisão automática.

Use evaluate(request,reviews). Resultado contém status e códigos, com texto apenas na seleção conservadora. BLOQUEAR, REVISAR e ESCLARECER não emitirão texto reformulado. verify_response compara a estrutura inteira com a decisão determinística; não verifica respostas da tarefa, porque o programa não a executa. Não trata aprovação como autorização.

Filtros de padrões são heurísticos: podem deixar passar ataques ou bloquear textos legítimos; não constituem proteção completa e não detectam todos os dados pessoais. O controle usa conferência literal exata e números/unidades reconhecidos por regex. Relações entre valores, escopo, polaridade e equivalência dependem de revisão contextual. Evidência verificada significa referência previamente aprovada pelo host, não teste automático de factualidade. Não usar com dados reais ou ações de alto impacto sem validação independente, política de dados, isolamento e execução com autorização separada.

Os totais históricos incluem texto original retido em caso de abstenção apenas para comparação contábil; nesse caso não há saída. Não foram medidos tokens de prompts de segurança, revisores, resposta, nem custos de inferência. O ganho 17,58% não é economia líquida de ponta a ponta. Os 36 testes unitários não constituem benchmark de detecção externa.

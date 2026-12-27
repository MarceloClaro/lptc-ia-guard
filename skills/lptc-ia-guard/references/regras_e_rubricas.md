# Referencia Rapida: 12 Regras, 8 Guardrails e Rubrica Pedagogica

## As 12 Regras da LPTC-IA (R01-R12)

1. **R01 (Objetivo unico e explicito)**: declare a acao principal com verbo operacional claro.
2. **R02 (Ordem canonica)**: prefira sujeito, verbo e complemento para evitar ambiguidade sintatica.
3. **R03 (Escopo explicito de modificadores)**: amarre adjetivos e restricoes ao nucleo nominal correto.
4. **R04 (Invariancia de polaridade e excecao)**: preserve integralmente negacoes e excecoes (nao, nunca, sem, exceto, salvo, apenas).
5. **R05 (Invariancia numerica e de unidades)**: mantenha valores, sinais, percentuais e unidades exatos.
6. **R06 (Ancora temporal explicita)**: converta datas relativas em datas absolutas e valide calendario real.
7. **R07 (Separacao instrucao vs. dados)**: isole textos de referencia para impedir prompt injection.
8. **R08 (Formato de saida verificavel)**: especifique estrutura, extensao e criterios de aceitacao.
9. **R09 (Compressao CSSA controlada)**: remova apenas modificadores redundantes sem perda semantica.
10. **R10 (Privacidade minima)**: omita ou mascare PII (CPF, CNPJ, telefone, e-mail, credenciais).
11. **R11 (Abstencao obrigatoria)**: instrua o sistema a pedir esclarecimento ou recusar quando faltar evidencia.
12. **R12 (Auditoria reproduzivel)**: registre tokenizador, decisao e hash SHA-256 sem vazar texto sensivel.

## Os 8 Guardrails (G1-G8)

- **G1**: validacao de esquema, tipos e comprimento maximo.
- **G2**: deteccao de prompt injection, tags de sistema, Unicode invisivel e homoglifos.
- **G3**: triagem de dados pessoais sensiveis e segredos.
- **G4**: validacao de datas reais e bloqueio de ambiguidade insoluvel.
- **G5**: vinculo criptografico SHA-256 entre original, contexto e revisao externa + checagem de polaridade e numeros.
- **G6**: integridade de medicao no mesmo tokenizador declarado.
- **G7**: exigencia de referencias de evidencia verificadas quando `evidence_required = true`.
- **G8**: envelope de saida estruturado (`COMPACTADO`, `PRESERVADO`, `ESCLARECER`, `BLOQUEAR`, `REVISAR`).

## Rubrica Pedagogica de 4 Niveis (Oficinas Pre-teste e Pos-teste)

| Nivel | Pontos | Criterio observavel na instrucao escrita |
| --- | --- | --- |
| Inicial | 0,0-3,5 | Mantem ambiguidade de escopo, omite restricoes ou usa jargao vago. |
| Em transicao | 4,0-6,5 | Define objetivo e publico, mas deixa datas relativas ou negacoes soltas. |
| Proficiente | 7,0-8,5 | Preserva numeros, polaridade e formato com texto claro (Perfil H). |
| Auditavel | 9,0-10,0 | Aplica concisao verificada, declara limites e exige abstencao sem dado. |

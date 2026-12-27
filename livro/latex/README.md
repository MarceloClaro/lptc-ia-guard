# LPTC-IA — Português técnico para inteligência artificial

Livro de Marcelo Claro Laranjeira, edição de trabalho 2026. Diagramação em A5, 370 páginas físicas (capa e contracapa incluídas), 12 módulos, 120 lições com oficinas, 120 cadernos completos, 120 ilustrações vetoriais e apêndices.

## Compilação
Instale TeX Live ou MiKTeX com XeLaTeX, os pacotes declarados em `preambulo.tex` e as fontes Liberation Serif, Liberation Sans e Liberation Mono (a paginação verificada depende destas fontes e da configuração editorial). Execute **na raiz do projeto**:

```sh
xelatex -interaction=nonstopmode -halt-on-error livro.tex
xelatex -interaction=nonstopmode -halt-on-error livro.tex
```

No Linux/macOS, alternativamente execute `sh compilar.sh`; no Windows, `compilar.bat`. O arquivo `livro.pdf` será criado. O compilador XeLaTeX deve estar instalado e disponível no PATH; não se distribui um binário do compilador neste pacote.

## Estrutura
- `livro.tex`: mestre modular; carrega capa, abertura, sumário, 12 módulos, apêndices, referências e contracapa.
- `modulos/modulo_01.tex` a `modulos/modulo_12.tex`: módulos editáveis, 30 páginas por módulo.
- `livro_unico.tex`: fonte LaTeX consolidada, sem dependências dos módulos. Compile duas vezes com XeLaTeX ou rode `sh compilar.sh livro_unico.tex`.
- `mapa_licoes.json`: mapa dos títulos e páginas das 120 lições, oficinas e respostas.
- `respostas_modelo.txt`: respostas-modelo e rótulos dos 120 diagramas (os módulos LaTeX já contêm o material diagramado).
- `codigo/evidencias_cadernos.py` e `codigo/EVIDENCIAS_CADERNOS.json`: reproduzem e documentam os exemplos computacionais executados, contagens em bytes UTF-8 (não tokens de LLM) e testes de alteração de fixtures. Execute `python codigo/evidencias_cadernos.py` para reproduzir.
- `VERIFICACAO.json`: verificação editorial e estrutural.
- `codigo/`: protótipos e corpus históricos, fixtures, testes e documentação. Execute os testes:
  ```sh
  cd codigo
  python -m unittest -v test_guard.py test_lptc_ia.py
  ```
- `teste_reexecucao.txt`: resultado da reexecução dos testes neste projeto.

## Limitações
Os resultados de contagem e de aceitação do piloto são históricos, não generalizáveis; as lições e exemplos didáticos não são medições novas. A LPTC-IA e seus guardrails são uma proposta experimental; não constituem norma homologada nem solução completa de segurança. A equivalência semântica exige avaliação contextual independente. A obra tem projeto gráfico e conteúdo próprios, inspirados na didática do capítulo público de Sandeco Macedo; não reproduz a identidade editorial do livro original. Antes de publicar, revisar autoria, referências e direitos editoriais e obter revisão por especialistas.

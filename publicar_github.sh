#!/usr/bin/env bash
set -euo pipefail

REPO_NAME="${1:-lptc-ia-guard}"

if command -v gh >/dev/null 2>&1; then
  echo "Criando repositório público '$REPO_NAME' no GitHub e enviando branch main..."
  gh repo create "$REPO_NAME" --public --source=. --remote=origin --push
else
  echo "GitHub CLI (gh) não encontrado."
  echo "Crie o repositório vazio '$REPO_NAME' em https://github.com/new e execute:"
  echo "  git remote add origin https://github.com/SEU_USUARIO/${REPO_NAME}.git"
  echo "  git push -u origin main"
fi

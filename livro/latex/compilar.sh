#!/bin/sh
set -eu
cd "$(dirname "$0")"
arquivo="${1:-livro.tex}"
if command -v xelatex >/dev/null 2>&1; then
  ENGINE=xelatex
else
  ENGINE=lualatex
fi
"$ENGINE" -interaction=nonstopmode -halt-on-error "$arquivo"
"$ENGINE" -interaction=nonstopmode -halt-on-error "$arquivo"

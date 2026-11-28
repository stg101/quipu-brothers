#!/usr/bin/env bash
#
# Descarga el corpus Open Quipu (ediciones Small, Medium y Large) usado en la
# Hackatón Global del Quipu 2026, y el PDF guía.
#
# Los archivos se guardan en recursos/data/ (ignorado por git; ver sección 8 de
# las bases: el dataset no se redistribuye en este repositorio público).
#
# Fuente: https://github.com/open-quipu/quipus  (licencia MIT, basado en
#         Open Khipu Repository 2.1.0 — https://doi.org/10.5281/zenodo.18025748)
#
# Uso:  bash recursos/descargar-corpus.sh
#
set -euo pipefail

# Commit fijado (pin) referenciado por la página oficial de la hackatón.
REF="00f56d77fd021ead55177dd046c34340638c2609"
RAW="https://raw.githubusercontent.com/open-quipu/quipus/${REF}"
API="https://api.github.com/repos/open-quipu/quipus/contents/large/csv?ref=${REF}"

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/data"
mkdir -p "$DIR"/small "$DIR"/medium "$DIR"/large/csv

echo ">> Small"
curl -fsSL "$RAW/small/quipus.sqlite" -o "$DIR/small/quipus.sqlite"
curl -fsSL "$RAW/small/cords.csv"     -o "$DIR/small/cords.csv"
curl -fsSL "$RAW/small/quipus.csv"    -o "$DIR/small/quipus.csv"

echo ">> Medium"
curl -fsSL "$RAW/medium/quipus.sqlite" -o "$DIR/medium/quipus.sqlite"
curl -fsSL "$RAW/medium/cords.csv"     -o "$DIR/medium/cords.csv"
curl -fsSL "$RAW/medium/quipus.csv"    -o "$DIR/medium/quipus.csv"

echo ">> Large (SQLite)"
curl -fsSL "$RAW/large/quipus.sqlite"  -o "$DIR/large/quipus.sqlite"

echo ">> Large (tablas CSV originales OKR / KH)"
curl -fsSL "$API" | grep '"name"' | sed 's/.*"name": *"//;s/".*//' | while IFS= read -r f; do
  [ -z "$f" ] && continue
  curl -fsSL "$RAW/large/csv/$f" -o "$DIR/large/csv/$f"
  echo "   - $f"
done

echo ">> PDF guía"
curl -fsSL "https://hackatonquipu.com/recursos/guia-reconstruir-un-quipu.pdf" \
  -o "$(dirname "$DIR")/guia-reconstruir-un-quipu.pdf"

echo "Listo. Corpus en: $DIR"

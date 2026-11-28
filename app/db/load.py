#!/usr/bin/env python3
"""Carga el corpus Open Quipu en Postgres por COPY.

Los datos se leen de recursos/oficiales/data/<edicion>/ (ignorado por git; se
obtiene con recursos/oficiales/descargar-corpus.sh). Las tablas las crea la
migración Kysely (db/migrate.ts), este script solo las llena.

Conexión por las env DB_* (ver db/.env.example), normalmente a través del
túnel IAP (localhost:55432). Uso:

    pip install -r app/db/requirements.txt
    python app/db/load.py                 # edición medium
    python app/db/load.py --edition small --truncate
"""
import argparse
import os
import sys
from pathlib import Path

import psycopg2

REPO_ROOT = Path(__file__).resolve().parents[2]


def load_dotenv(path: Path) -> None:
    """Carga sencilla de un archivo .env (sin dependencias)."""
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        os.environ.setdefault(key.strip(), val.strip().strip('"').strip("'"))


# COPY por tabla: (archivo CSV, columnas en orden del CSV)
TABLES = {
    "quipus": "quipu_id, alias, museum, provenance, okr_ids, image_url",
    "cords": (
        "cord_id, quipu_id, record_index, recorded_order, total_value, "
        "color_pattern, value_status, color_status, okr_level, parent_cord_id, "
        "okr_classification, okr_group_id, group_spacing_cm"
    ),
}
# quipus primero: cords referencia quipus (FK).
ORDER = ["quipus", "cords"]


def main() -> int:
    ap = argparse.ArgumentParser(description="Carga el corpus Open Quipu en Postgres.")
    ap.add_argument("--edition", default="medium", choices=["small", "medium", "large"])
    ap.add_argument("--truncate", action="store_true", help="vacía las tablas antes de cargar")
    args = ap.parse_args()

    load_dotenv(REPO_ROOT / "app" / "db" / ".env")
    data_dir = REPO_ROOT / "recursos" / "oficiales" / "data" / args.edition
    if not data_dir.is_dir():
        sys.exit(f"No existe {data_dir}. Corre primero recursos/oficiales/descargar-corpus.sh")

    conn = psycopg2.connect(
        host=os.environ.get("DB_HOST", "127.0.0.1"),
        port=int(os.environ.get("DB_PORT", "55432")),
        dbname=os.environ.get("DB_NAME", "quipu"),
        user=os.environ.get("DB_USER", "quipu"),
        password=os.environ.get("DB_PASSWORD"),
    )
    conn.autocommit = False
    cur = conn.cursor()

    if args.truncate:
        # orden inverso por la FK
        cur.execute("TRUNCATE cords, quipus RESTART IDENTITY")
        print("Tablas vaciadas.")

    for table in ORDER:
        csv_path = data_dir / f"{table}.csv"
        if not csv_path.exists():
            print(f"(saltado) no hay {csv_path.name} en {args.edition}")
            continue
        cols = TABLES[table]
        copy_sql = (
            f"COPY {table} ({cols}) FROM STDIN "
            f"WITH (FORMAT csv, HEADER true, NULL '')"
        )
        # utf-8-sig quita el BOM del header
        with open(csv_path, "r", encoding="utf-8-sig") as fh:
            cur.copy_expert(copy_sql, fh)
        cur.execute(f"SELECT count(*) FROM {table}")
        print(f"{table}: {cur.fetchone()[0]} filas")

    conn.commit()
    cur.close()
    conn.close()
    print(f"Listo. Corpus '{args.edition}' cargado.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

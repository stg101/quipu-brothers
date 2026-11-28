import { Kysely, sql } from 'kysely'

// Esquema del corpus Open Quipu (edición Medium): fichas de quipus + cuerdas
// (con subsidiarias vía parent_cord_id / okr_level). Los DATOS no viven aquí;
// se cargan con db/load.py desde recursos/oficiales/data/ (ignorado por git).

export async function up(db: Kysely<any>): Promise<void> {
  await sql`
    CREATE TABLE quipus (
      quipu_id    TEXT PRIMARY KEY,
      alias       TEXT,
      museum      TEXT,
      provenance  TEXT,
      okr_ids     JSONB,
      image_url   TEXT
    )
  `.execute(db)

  await sql`
    CREATE TABLE cords (
      cord_id            TEXT PRIMARY KEY,
      quipu_id           TEXT NOT NULL REFERENCES quipus (quipu_id),
      record_index       INTEGER,
      recorded_order     INTEGER,
      total_value        INTEGER,
      color_pattern      TEXT,
      value_status       TEXT,
      color_status       TEXT,
      okr_level          INTEGER,
      parent_cord_id     TEXT,
      okr_classification TEXT,
      okr_group_id       TEXT,
      group_spacing_cm   REAL
    )
  `.execute(db)

  // Accesos frecuentes del análisis: por quipu, por grupo, y las subsidiarias.
  await sql`CREATE INDEX cords_quipu_idx  ON cords (quipu_id)`.execute(db)
  await sql`CREATE INDEX cords_group_idx  ON cords (okr_group_id)`.execute(db)
  await sql`CREATE INDEX cords_parent_idx ON cords (parent_cord_id) WHERE parent_cord_id IS NOT NULL`.execute(db)
}

export async function down(db: Kysely<any>): Promise<void> {
  await sql`DROP TABLE IF EXISTS cords`.execute(db)
  await sql`DROP TABLE IF EXISTS quipus`.execute(db)
}

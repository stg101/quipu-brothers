import { promises as fs } from 'fs'
import * as path from 'path'
import * as dotenv from 'dotenv'
import { Pool } from 'pg'
import { Kysely, Migrator, PostgresDialect, FileMigrationProvider } from 'kysely'

// Runner de migraciones Kysely. Se conecta a Postgres por el túnel IAP
// (localhost:55432 por defecto; ver infra/tunnel.sh y db/.env.example).
//   npm run migrate          -> aplica las pendientes
//   npm run migrate:down     -> revierte la última
//   npm run migrate:status   -> lista aplicadas / pendientes
dotenv.config({ path: path.join(__dirname, '.env') })

const db = new Kysely<any>({
  dialect: new PostgresDialect({
    pool: new Pool({
      host: process.env.DB_HOST ?? '127.0.0.1',
      port: Number(process.env.DB_PORT ?? 55432),
      database: process.env.DB_NAME ?? 'quipu',
      user: process.env.DB_USER ?? 'quipu',
      password: process.env.DB_PASSWORD,
    }),
  }),
})

const migrator = new Migrator({
  db,
  provider: new FileMigrationProvider({
    fs,
    path,
    migrationFolder: path.join(__dirname, 'migrations'),
  }),
})

async function main() {
  const cmd = process.argv[2] ?? 'up'

  if (cmd === 'status') {
    const migrations = await migrator.getMigrations()
    for (const m of migrations) {
      console.log(`${m.executedAt ? '✓ aplicada ' : '· pendiente'}  ${m.name}`)
    }
    await db.destroy()
    return
  }

  const { error, results } =
    cmd === 'down' ? await migrator.migrateDown() : await migrator.migrateToLatest()

  results?.forEach((r) =>
    console.log(`${r.status === 'Success' ? '✓' : '✗'} ${r.direction} ${r.migrationName}`),
  )

  await db.destroy()
  if (error) {
    console.error('Error en la migración:', error)
    process.exit(1)
  }
}

main()

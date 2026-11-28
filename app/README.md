# app — aplicación y base de datos (Quipu Brothers)

Código de la aplicación (TypeScript/Node, en adelante) y la gestión de la base de datos del corpus.

```
app/
├── package.json         # kysely, pg, tsx (toolchain Node/TS)
├── db/
│   ├── migrations/      # migraciones Kysely (esquema versionado)
│   ├── migrate.ts       # runner: npm run migrate / migrate:down / migrate:status
│   ├── load.py          # carga el corpus (COPY) desde recursos/oficiales/data/
│   ├── requirements.txt # psycopg2 para el loader
│   └── .env.example     # conexión (copiar a .env; .env está git-ignored)
└── src/                 # (futuro) código de la aplicación
```

## Puesta en marcha

Necesitás la infra de GCP levantada y el túnel IAP abierto (ver [`../infra/README.md`](../infra/README.md)).

```sh
# 1) dependencias
npm install
pip install -r db/requirements.txt

# 2) conexión
cp db/.env.example db/.env
terraform -chdir=../infra/terraform output -raw db_password   # pegar en db/.env

# 3) esquema + datos (con el túnel IAP corriendo)
npm run migrate          # crea las tablas (quipus, cords)
python db/load.py        # carga Medium (--edition small|medium|large, --truncate)
```

## Migraciones (Kysely)

- Cada cambio de esquema es un archivo nuevo en `db/migrations/NNNN_nombre.ts` (nunca editar uno ya aplicado).
- `npm run migrate` aplica las pendientes; `npm run migrate:status` muestra el estado.
- Más adelante: `npm run codegen` genera tipos TS desde el esquema real (queries type-safe en el app).

## Datos: nunca se commitean

El loader lee de `recursos/oficiales/data/` (ignorado por git). Al repo va **el esquema y el código**, no los datos ni las credenciales (sección 8 de las bases).

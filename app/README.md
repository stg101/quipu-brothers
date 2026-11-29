# app — aplicación y base de datos (Quipu Brothers)

Código de la aplicación (TypeScript/Node, en adelante) y la gestión de la base de datos del corpus.

## Demo interactiva — seguir el hilo

Interfaz React + TypeScript + Vite, animaciones Motion e iconos Lucide. Las fuentes DM Sans e IBM Plex Mono se sirven localmente; la interfaz no depende de una CDN. React, Vite y Motion tienen licencia MIT; Lucide usa ISC; las fuentes usan SIL OFL 1.1 (sus licencias se conservan en los paquetes).

Requisitos: Node 22.12+ (o una versión más reciente compatible con Vite), npm y Python 3.11+. Descargar primero los recursos oficiales con `bash recursos/oficiales/descargar-corpus.sh`, desde la raíz. El explorador lee `data/modelo-huanuco/cords.csv` y `data/medium/quipus.sqlite`; los otros capítulos consultan las tablas derivadas y los documentos públicos del equipo en `recursos/equipo/hallazgos/`.

```sh
cd app
npm ci
npm run dev
# Abrir http://127.0.0.1:5173
```

Un único comando inicia Vite (5173) y la API Python local (5174). `Ctrl+C` detiene ambos. La demo no necesita Postgres, credenciales ni el túnel IAP. Se limita a localhost; no está publicada. Nunca exponer la API ni sus respuestas como archivos públicos: los datos del corpus mantienen las restricciones de las bases.

```sh
npm run test:demo   # Reproduce el perfil del modelo y las 52 coincidencias de H-001
npm run build      # Tipado y compilación de React
npm run preview    # Vista local de la compilación, con la misma API
```

### Recorrido de la investigación

Cada capítulo es una página vertical. Su índice lleva a las distintas preguntas y permite detenerse en los ejemplos interactivos. No hay que sustituir una fase por otra en una única gráfica para leer el razonamiento completo. El texto principal usa 16–18 px, los controles al menos 14 px y las notas 13 px; los colores de texto son oscuros sobre superficies claras.

| Capítulo | Rondas documentadas | Evidencia principal | Interacciones |
| --- | --- | --- | --- |
| 1. Partir de Huánuco | 1–2 | H-001 + hipótesis inicial del equipo | Explorar el tramo del modelo, comparar 52 fichas, reordenar grupos, contrastar perfil monótono y revisar pruebas iniciales. |
| 2. Revisar los datos | 2–3 | H-002 | Clasificación de 587 fichas, inspección de las nueve alertas físicas y distinción entre ancho de grupo y hueco. |
| 3. Reunir las señales | 3 | H-003–H-004 | Explorar el Top 5 consolidado, retirar la señal de dirección de nudos y comparar nudos frente a torsión. |
| 4. Seguir las cuentas | 3–4 | H-004–H-005 | Cabeceras de QU0184, trío atado de Leymebamba y límites de los vínculos entre piezas. |
| 5. Ampliar la búsqueda | 5 | H-006–H-009 | Deducciones de Incahuasi, ocho columnas de QU0131, funciones posicionales de color y plantillas frente a clustering. |
| 6. Volver a contrastar | 6 A–C | H-010–H-011 | Pares iguales y cuerdas sin nudos, hipótesis no generalizadas y control por tipo físico de nudo. |
| 7. Conectar los registros | 6 D | H-012, con H-006/H-009 | Redes de Puruchuco e Incahuasi, pares entre colecciones y clasificación de las 42 plantillas. |
| 8. Revalidar lo encontrado | Consolidación | H-013–H-015 | Perfil M=6 distinto de Huánuco, sumadoras adyacentes, árboles multicolores y controles de evidencia física. |

Este es un recorrido editorial del razonamiento por rondas, no una cronología de horas inventadas. Se contrastaron el índice, los 15 hallazgos, los scripts asociados y el orden del pipeline en `analisis/README.md`, la idea inicial y las guías HTML del equipo. Los hallazgos consolidados pueden integrar correcciones posteriores; se priorizan sus límites actuales frente a formulaciones antiguas más amplias de las guías (p. ej. se distingue el ancho de 9,3 cm del hueco de 0,5 cm, y se informa la dependencia de QU0552 de la dirección de nudos).

Los documentos originales se pueden abrir desde cada sección. `/api/findings/H-001` admite únicamente los identificadores H-001–H-015 y lee sus README; `/api/journey` carga en memoria las tablas derivadas de taxonomía, artefactos, sensibilidad y física. No existe acceso arbitrario al sistema de archivos.

**Evidencia y límites:** el servidor agrupa las cuerdas 7–21 del CSV de Huánuco en los seis tramos cromáticos del perfil H6: `[360, 440, 240, 180, 40, 120]`. No son los siete grupos de espaciado de `model_group_spacing.csv` (los espaciados del modelo son ilustrativos). Busca en Medium las mejores ventanas de seis grupos OKR consecutivos con sumas positivas, al menos 80 % de valores conocidos y coseno ≥ 0,95; permite ambos sentidos y conserva `NULL ≠ 0`. Replica las 52 fichas de [H-001](../recursos/equipo/hallazgos/H-001-jerarquia-magnitudes-y-controles-nulos/README.md), incluidas sus limitaciones. El servidor no ejecuta el análisis científico de permutaciones durante la interacción: los resultados 52 / 22,093 y 52 / 61 están documentados en H-001. La mezcla de pantalla solo ilustra el movimiento de grupos completos. Las cuerdas se dibujan en su orden (o sentido inverso indicado); las longitudes y geometrías de los nudos no se reconstruyen. Los colores son aproximaciones de códigos, no mediciones del objeto.

Los registros oficiales se leen en memoria y **no** se copian al bundle de React ni se versionan. La API devuelve solo los tramos coincidentes para exploración local. El uso de IA está declarado por componente en el README raíz.

```
app/
├── package.json         # kysely, pg, tsx (toolchain Node/TS)
├── db/
│   ├── migrations/      # migraciones Kysely (esquema versionado)
│   ├── migrate.ts       # runner: npm run migrate / migrate:down / migrate:status
│   ├── load.py          # carga el corpus (COPY) desde recursos/oficiales/data/
│   ├── requirements.txt # psycopg2 para el loader
│   └── .env.example     # conexión (copiar a .env; .env está git-ignored)
├── demo/                # API Python local y pruebas de evidencia
├── scripts/dev.mjs      # inicia y detiene API + Vite
└── src/                 # recorrido React, capítulos y dibujos interactivos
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

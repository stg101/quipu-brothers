# Quipu Brothers — Hackatón Global del Quipu 2026

Solución del equipo **Quipu Brothers** para la [Hackatón Global del Quipu 2026](https://hackatonquipu.com/bases) (Cusco, 27-29 de noviembre de 2026).

El objetivo del evento es lograr un avance verificable en el desciframiento del quipu a partir de un modelo etnohistórico de referencia y un corpus arqueológico. Las bases completas están en [`BASES.md`](./BASES.md).

## Pregunta guía

- **Pregunta principal:** _(por definir — nivel 1, 2 o 3)_
- **Preguntas secundarias:** _(por definir)_

| Nivel | Pregunta |
| --- | --- |
| 1 | ¿Qué quipus del corpus presentan patrones estructurales, numéricos y cromáticos compatibles con el modelo etnohistórico? |
| 2 | ¿Cuáles son los cinco quipus arqueológicos del corpus que mejor representan el género del modelo etnohistórico y qué evidencias sustentan su selección? |
| 3 | ¿Cómo demostrar que las correspondencias identificadas responden a una regularidad verificable y no a una coincidencia? |

## Estructura del repositorio

```
.
├── analisis/                       # Scripts Python reproducibles (solo lectura sobre el corpus)
├── app/                            # App Node/TS, migraciones Kysely y loader de BD
├── infra/                          # Terraform (Postgres privado en GCP) y túnel IAP
├── recursos/
│   ├── oficiales/                  # Referencias oficiales (data/ ignorado por git)
│   └── equipo/                     # Notas, borradores y hallazgos (H-001, H-002, H-003)
├── BASES.md                        # Bases y reglas oficiales de la hackatón (referencia)
├── LICENSE                         # Licencia MIT
└── README.md                       # Este archivo
```

## Reproducción

### Requisitos

- Python 3.11+ (`numpy`, `scipy` — ver [`analisis/requirements.txt`](./analisis/requirements.txt))
- Corpus oficial descargado localmente en `recursos/oficiales/data/` (ignorado por git)

### Pasos

```bash
# 1. Clonar el repositorio
git clone <url-del-repo>
cd quipu-brothers

# 2. Descargar el corpus oficial Open Quipu y el modelo Huánuco (no redistribuido aquí)
bash recursos/oficiales/descargar-corpus.sh

# 3. Instalar dependencias de análisis
python3 -m venv .venv && source .venv/bin/activate
pip install -r analisis/requirements.txt

# 4. Ejecutar el pipeline reproducible del avance inicial (ver analisis/README.md)
python3 analisis/01_controles_nulos_h6.py
python3 analisis/02_detector_planificacion.py
python3 analisis/03_taxonomia_y_auditoria_large.py
```

## Uso del corpus

> Qué quipus se usaron, cómo se filtraron o muestrearon y qué evidencias se obtuvieron.
> **El corpus oficial no se redistribuye en este repositorio** (prohibido por las bases, sección 8). Aquí solo se documenta su uso.

- **Ediciones empleadas:** Open Quipu **Medium** (600 quipus, 587 fichas con nivel 1, 52 706 cuerdas con subsidiarias y espaciados) y **Large** (38 tablas OKR/Ascher para auditoría física de terminaciones, nudos, direcciones `S`/`Z`, posiciones verticales y `NOTES`), contrastadas contra la reconstrucción del **Modelo de Huánuco (`QU1001`)**.
- **Filtrado y taxonomía reproducible ([`H-002`](./recursos/equipo/hallazgos/H-002-taxonomia-y-auditoria-medium-vs-large/README.md)):** de las 587 fichas L1, se clasificaron y excluyeron 379 fichas (217 fragmentarias/escasas, 84 seriadas cromáticas, 43 tallies planos, 33 sumación y 2 planas), aislando **208 `protocolo_multibloque`** (donde cae `QU1001`). La auditoría en `large` descartó además 8 falsos positivos de "múltiplos de 10" por rotura física (62–90% de cuerdas rotas) o desplazamiento ×10 documentado en `NOTES`.
- **Evidencias principales:**
  - Regularidad estadística robusta de **ordenamiento jerárquico de magnitudes** en grupos OKR (`z = +7.54`, `p = 0.0005`, 1 999 permutaciones de grupos intactos) junto con límites demostrados frente a `H6` y el número 6 ([`H-001`](./recursos/equipo/hallazgos/H-001-jerarquia-magnitudes-y-controles-nulos/README.md)).
  - Candidato #1 verificado del género planificación: **`QU0552` (`PE037`, Huacho)** — 26 cuerdas, único en 587 con aritmética exacta de tercios + `m20` (`p = 1.0e-12`), doble bipartición física (vacío `9.3 cm` + transición única `S→Z` con salto vertical) y reconstrucción forense del cuarteto de cierre `4×(500+50)` — junto al Top 5 preliminar con `QU0184`, `QU0442`, `QU0051` y `QU0032` ([`H-003`](./recursos/equipo/hallazgos/H-003-qu0552-y-top5-genero-planificacion/README.md)).

## Declaración de uso de IA

De acuerdo con la sección 9 de las bases, se declara **qué herramientas de IA se usaron y en qué partes**. Esta tabla es un documento vivo: **cada vez que la IA interviene en una parte nueva del proyecto, se agrega una fila** (herramienta · parte/componente · qué hizo). El equipo puede explicar cualquier módulo en sus propias palabras.

| Herramienta de IA | Parte / componente | Qué hizo |
| --- | --- | --- |
| Claude Code (Anthropic) | Infraestructura del repo | Estructura del repositorio, `.gitignore`, licencia MIT, `AGENTS.md`. |
| Claude Code (Anthropic) | Documentación | Extracción y formateo de las bases a `BASES.md`, redacción del README y de los READMEs de recursos. |
| Claude Code (Anthropic) | Recursos / corpus | Catálogo del corpus Open Quipu y script de descarga (`recursos/oficiales/descargar-corpus.sh`). |
| Claude Code (Anthropic) | Gestión de tareas | Creación de las tareas iniciales en Linear. |
| Claude Code (Anthropic) | Infraestructura y base de datos (`app/`, `infra/`) | Scaffold de Terraform (Postgres privado en GCP), migraciones Kysely del esquema del corpus y loader Python (`db/load.py`). |
| Antigravity / Gemini (Google) | Transcripción de la presentación (`recursos/oficiales/presentacion.md`) | Extracción de audio con `ffmpeg` y transcripción íntegra a Markdown del video de inauguración y presentación del modelo (`presentacion.mp4`). |
| Antigravity / Gemini (Google) | Orquestación de investigación, taxonomía y auditoría forense (`analisis/03_taxonomia_y_auditoria_large.py`, `H-002`, `H-003`) | Coordinación del loop de 2 rondas sobre Medium + Large, diseño de la taxonomía estructural de 587 fichas, auditoría forense de `QU0552` (`S→Z` y rotura a 8 cm) y descarte de artefactos de rotura/codificación en `large/quipus.sqlite`; redacción de fichas `H-001`–`H-003` y empaquetado reproducible en `analisis/`. |
| Codex (OpenAI) | Controles nulos y pruebas anti-artefacto (`analisis/01_controles_nulos_h6.py`, `H-001`) | Barrido de patrones cromáticos `A-B-A-B-A-B`, pruebas permutacionales (1 999 permutaciones) para 1A/1B/1C, test de especificidad de las 360 permutaciones de `H6`, nulo estricto de grupos intactos, contraste del número 6 y cruce con cuotas. |
| Claude Code (Anthropic) | Detector de aritmética de planificación y auditoría inicial (`analisis/02_detector_planificacion.py`, `H-003`) | Evaluación de firmas numéricas y macro-partición (con descarte autocrítico de 50/50 y coseno `P15`), cálculo de tasa base empírica (34.6%) y p-valores binomiales por ficha, detección inicial de `QU0552` y auditoría de metadatos/notas en `large/quipus.sqlite`. |

> Pendiente de declarar conforme se avance: Ronda 3, visualización/demo en vivo, slides del pitch, etc.

## Equipo

**Quipu Brothers**

- Ricardo Yrupailla Meza
- David Yrupailla Meza
- Jean Paul Yrupailla Meza
- Luigui Mamani Rojas

## Licencia

Distribuido bajo licencia [MIT](./LICENSE), compatible con lo exigido en la sección 8 de las bases.

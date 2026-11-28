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

# 4. Ejecutar el pipeline reproducible (Rondas 1–4; ver analisis/README.md)
python3 analisis/01_controles_nulos_h6.py
python3 analisis/02_detector_planificacion.py
python3 analisis/03_taxonomia_y_auditoria_large.py
python3 analisis/04_nulo_multidimensional.py
python3 analisis/05_desciframiento_interno.py
python3 analisis/06_variables_constructivas_large.py
python3 analisis/07_leymebamba_nulo_interquipu.py
python3 analisis/08_leymebamba_autopsia_rv.py
```

## Uso del corpus

> Qué quipus se usaron, cómo se filtraron o muestrearon y qué evidencias se obtuvieron.
> **El corpus oficial no se redistribuye en este repositorio** (prohibido por las bases, sección 8). Aquí solo se documenta su uso.

- **Ediciones empleadas:** Open Quipu **Medium** (600 quipus, 587 fichas con nivel 1, 52 706 cuerdas con subsidiarias y espaciados) y **Large** (38 tablas OKR/Ascher para auditoría física de terminaciones, nudos, direcciones `S`/`Z`, anclajes `R`/`V`, torsión, posiciones verticales y `NOTES`), contrastadas contra la reconstrucción del **Modelo de Huánuco (`QU1001`)**.
- **Filtrado y taxonomía reproducible ([`H-002`](./recursos/equipo/hallazgos/H-002-taxonomia-y-auditoria-medium-vs-large/README.md)):** de las 587 fichas L1, se clasificaron y excluyeron 379 fichas (217 fragmentarias/escasas, 84 seriadas cromáticas, 43 tallies planos, 33 sumación y 2 planas), aislando **208 `protocolo_multibloque`** (donde cae `QU1001`). La auditoría en `large` expuso **9 falsos positivos** de "múltiplos de 10" por rotura física (62–90% rotos), desplazamiento ×10 en `NOTES` o nudos `TF` recodificados (`QU0434`), dejando un universo limpio de `U2 = 150`–`153` protocolos íntegros.
- **Evidencias principales:**
  - Regularidad estadística robusta de **ordenamiento jerárquico de magnitudes** en grupos OKR (`z = +7.54`, `p = 0.0005`, 1 999 permutaciones de grupos intactos) junto con límites demostrados frente a `H6` y el número 6 ([`H-001`](./recursos/equipo/hallazgos/H-001-jerarquia-magnitudes-y-controles-nulos/README.md)).
  - **Convergencia multidimensional condicional y Top 5 consolidado ([`H-003`](./recursos/equipo/hallazgos/H-003-qu0552-y-top5-genero-planificacion/README.md)):** bajo 10 000 permutaciones estratificadas en `U2`, 5 fichas alcanzan `≥ 4` señales vs `1.543` esperadas (`p = 0.0077`, `Bonf-6 = 0.0462`), lideradas por **`QU0552`** (`FWER = 0.0127`, condicional a `S3`; densidad 100% tercios+`m20`, `p_mix = 7.1e-9`) junto a **`QU0184`** (`18/18` en sensibilidad), **`QU0242`** (`18/18`), **`QU0051`** (`10/18`) y **`QU0032`** (triple cerradura constructiva).
  - **Desciframiento contable interno y censo constructivo en `Large` ([`H-004`](./recursos/equipo/hallazgos/H-004-desciframiento-interno-y-variables-constructivas-large/README.md)):** en `QU0184`, la cabecera `#2 = 23 500 (MB)` totaliza sus 17 subsidiarias `MB = 23 204` (`98.7%`); `TWIST`/`FIBER` presentan `0` biparticiones limpias en 281 quipus íntegros; solo 4/153 protocolos muestran triple cerradura alineada (`QU0552`, `QU0032`, `QU0452`, `QU0374`); y los tres candidatos de Leymebamba (`QU0242`, `QU0241`, `QU0244`) forman un paquete físico atado en el cordón principal.
  - **Caso de contraste de Sierra — Leymebamba `LC1-257` ([`H-005`](./recursos/equipo/hallazgos/H-005-leymebamba-lc1-257-resumen-vr-y-nulo-interquipu/README.md)):** segundo desciframiento contable interno confirmado en `QU0244` (convenio `V detalle → R resumen`: `G6 = 2 018 = #57`, `G8 = 220 = #60`, `G7 = 2 761 ≈ #58+#59 = 2 763`), mientras el control nulo inter-quipu (1 000 lotes externos, FWER66) descarta vínculos contables entre piezas atadas por encima del azar.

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
| Antigravity / Gemini (Google) | Orquestación de investigación, taxonomía y auditoría forense (`analisis/03_taxonomia_y_auditoria_large.py`, `H-002`, `H-003`) | Coordinación del loop de Rondas 1–4 sobre Medium + Large, diseño de la taxonomía estructural de 587 fichas, auditoría forense de `QU0552` (`S→Z` y rotura a 8 cm) y descarte de artefactos de rotura/codificación en `large/quipus.sqlite`; redacción de fichas `H-001`–`H-005` y empaquetado reproducible en `analisis/`. |
| Codex (OpenAI) | Controles nulos y pruebas anti-artefacto (`analisis/01_controles_nulos_h6.py`, `H-001`) | Barrido de patrones cromáticos `A-B-A-B-A-B`, pruebas permutacionales (1 999 permutaciones) para 1A/1B/1C, test de especificidad de las 360 permutaciones de `H6`, nulo estricto de grupos intactos, contraste del número 6 y cruce con cuotas. |
| Claude Code (Anthropic) | Detector de aritmética de planificación y auditoría inicial (`analisis/02_detector_planificacion.py`, `H-003`) | Evaluación de firmas numéricas y macro-partición (con descarte autocrítico de 50/50 y coseno `P15`), cálculo de tasa base empírica (34.6%) y p-valores binomiales por ficha, detección inicial de `QU0552` y auditoría de metadatos/notas en `large/quipus.sqlite`. |
| Codex (OpenAI) | Nulo multidimensional y auditoría de sensibilidad (`analisis/04_nulo_multidimensional.py`, `H-003`) | 10 000 permutaciones estratificadas en `U1`/`U2`, p-valores individuales y FWER (con control dependiente `S2/S5` + observabilidad `S/Z`), corrección geométrica del ancho `9.3 cm` de G6 y densidad de tercios en `QU0552`, y barrido de sensibilidad en 18 configuraciones del Top 5. |
| Claude Code (Anthropic) | Desciframiento interno y auditoría `S↔Z` (`analisis/05_desciframiento_interno.py`, `H-003`, `H-004`) | Comprobación contable de `QU0184` (`#2 = 23 500 MB` ≈ 17 subs `MB = 23 204`, 98.7%), descarte nulo de la hipótesis `×3 ≈ 28 000` (14.2% al azar), descarte de `QU0442` como inventario y auditoría de `TWIST`/`ATTACHMENT`/dirección de nudos en los quipus `S↔Z`. |
| Antigravity / Gemini (Google) | Censo de variables constructivas en `Large` (`analisis/06_variables_constructivas_large.py`, `H-002`, `H-004`) | Censo de `ATTACHMENT` (`R↔V`), `TWIST`, `FIBER` y saltos verticales de nudos sobre los 153 protocolos limpios, exposición del 9.º artefacto (`QU0434`, nudos `TF`), identificación de las 4 triples cerraduras constructivas, detección de `QU0505` (`17R→15V`) y verificación del paquete vinculado de Leymebamba (`QU0242`/`QU0241`/`QU0244`). |
| Codex (OpenAI) | Control nulo inter-quipu de Leymebamba (`analisis/07_leymebamba_nulo_interquipu.py`, `H-005`) | Comparación de los lotes `LC1-257` (6 piezas y trío atado `C/D/F`) y `LC1-109` (8 piezas) contra 1 000 lotes externos nulos (FWER66), demostrando ausencia de vínculos contables inter-quipu significativos tras corrección múltiple y ajuste monótono en `QU0240`. |
| Claude Code (Anthropic) | Autopsia física y etnohistórica de Leymebamba (`analisis/08_leymebamba_autopsia_rv.py`, `H-005`) | Extracción de notas Urton/Brezine, mapas `R`/`V` y `S`/`Z`, comprobación de subsidiarias no totalizadoras y análisis de los bloques `V` frente al resumen `11R` en `QU0244` (`LC1-257F`). |
| Antigravity / Gemini (Google) | Síntesis de Leymebamba y verificación del resumen `V→R` (`H-005`) | Censo inicial de los 22 quipus de Leymebamba, identificación de las coincidencias exactas `G6 = 2 018 = #57`, `G8 = 220 = #60` y `G7 = 2 761 ≈ #58+#59 = 2 763` en `QU0244`, y documentación de `H-005`. |

> Pendiente de declarar conforme se avance: visualización/demo en vivo, slides del pitch, etc.

## Equipo

**Quipu Brothers**

- Ricardo Yrupailla Meza
- David Yrupailla Meza
- Jean Paul Yrupailla Meza
- Luigui Mamani Rojas

## Licencia

Distribuido bajo licencia [MIT](./LICENSE), compatible con lo exigido en la sección 8 de las bases.

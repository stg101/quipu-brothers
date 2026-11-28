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
├── BASES.md      # Bases y reglas oficiales de la hackatón (referencia)
├── LICENSE       # Licencia MIT
└── README.md     # Este archivo
```

_(Se irá ampliando con el código, los datos derivados y los resultados durante el evento.)_

## Reproducción

> Instrucciones de reproducción. Se completan a medida que se agregue código.

### Requisitos

- _(por definir — p. ej. Python 3.x, dependencias)_

### Pasos

```bash
# 1. Clonar el repositorio
git clone <url-del-repo>
cd quipu-brothers

# 2. (pendiente) instalar dependencias
# 3. (pendiente) ejecutar el pipeline
```

## Uso del corpus

> Qué quipus se usaron, cómo se filtraron o muestrearon y qué evidencias se obtuvieron.
> **El corpus oficial no se redistribuye en este repositorio** (prohibido por las bases, sección 8). Aquí solo se documenta su uso.

- _(por definir)_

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

> Pendiente de declarar conforme se avance: análisis de patrones, consultas sobre el corpus, slides del pitch, etc.

## Equipo

**Quipu Brothers**

- Ricardo Yrupailla Meza
- David Yrupailla Meza
- Jean Paul Yrupailla Meza
- Luigui Mamani Rojas

## Licencia

Distribuido bajo licencia [MIT](./LICENSE), compatible con lo exigido en la sección 8 de las bases.

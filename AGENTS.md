# AGENTS.md

Guía para cualquier agente de IA (Claude Code u otro) que trabaje en este repositorio.

## Objetivo del proyecto

Somos el equipo **Quipu Brothers** en la [Hackatón Global del Quipu 2026](https://hackatonquipu.com/bases).

Meta: lograr un **avance verificable en el desciframiento del quipu** a partir del modelo etnohistórico de referencia (Quipu de Huánuco) y del corpus arqueológico Open Quipu, con una solución **transparente, reproducible y explicable**.

Las tres preguntas guía (declaramos una principal):

1. ¿Qué quipus del corpus presentan patrones estructurales, numéricos y cromáticos compatibles con el modelo?
2. ¿Cuáles son los cinco quipus que mejor representan el género del modelo y qué evidencias los sustentan?
3. ¿Cómo demostrar que las correspondencias son una regularidad verificable y no una coincidencia?

## Regla principal: seguir SIEMPRE las bases

Las reglas oficiales están en [`BASES.md`](./BASES.md). **El agente debe respetarlas en todo momento.** Puntos críticos:

- **Licencia abierta** (sección 8): el repo es público con licencia **MIT**. No introducir código ni dependencias incompatibles.
- **No redistribuir el dataset** (sección 8): el corpus oficial va en `recursos/oficiales/data/`, que está **ignorado por git**. Nunca commitear datos del corpus al repositorio público.
- **Transparencia** (secciones 8 y 9): reglas, supuestos y límites visibles. El equipo debe poder explicar cualquier módulo en sus propias palabras.
- **Declarar el uso de IA** (sección 9): la tabla "Declaración de uso de IA" del [`README.md`](./README.md) es un documento vivo y se declara **por componente** (herramienta · parte/componente · qué hizo), no de forma general. **Cada vez que un agente de IA interviene en una parte nueva del proyecto, debe agregar su fila a esa tabla en el mismo cambio.** El estándar real es poder explicar cada módulo en palabras propias y no ocultar uso sustancial de IA.
- **Trabajo original durante el evento** (sección 9): nada preparado de antemano ni copiado sin declarar.
- **Reproducibilidad** (entregable 1): dejar instrucciones de reproducción claras.

## Si algo se desvía de las bases → pedir aprobación

> [!IMPORTANT]
> Si una tarea, decisión o cambio **podría apartarse de las bases** (o hay duda sobre si las cumple), el agente **no lo ejecuta por su cuenta**: debe **detenerse, explicar el conflicto al usuario y pedir aprobación explícita** antes de continuar.

Esto incluye, por ejemplo: cambiar la licencia, commitear datos del corpus, usar fuentes o datos no autorizados, ocultar el uso de IA, o cualquier acción que la sección 15 (Descalificación) pueda penalizar. Ante la duda, preguntar.

## Convenciones del repositorio

- **Commits:** cada cambio va firmado únicamente por la persona (usuario) que lo realizó. La autoría de los commits es individual, no compartida.
- **Estructura de recursos:**
  - `recursos/oficiales/` → material original de la organización (no se modifica).
  - `recursos/equipo/` → lo que produce el equipo:
    - `borradores/<persona>/` → trabajo personal; estructura libre, no editar la de otro sin avisar.
    - `notas/` → notas compartidas / en limpio (p. ej. `idea-inicial.md`).
    - `hallazgos/` → patrones con evidencia (copiar `PLANTILLA.md` por cada hallazgo).
- **Idioma:** español para documentación y comunicación del equipo.
- **Gestión de tareas:** las tareas viven en Linear (workspace `quipu-hackaton`, proyecto *Quipu Brothers*).

## Equipo

- Ricardo Yrupailla Meza — configuración del proyecto, repositorio, Linear y colaboración.
- David Yrupailla Meza — investigación de patrones en los quipus.
- Luigui Mamani Rojas — investigación de patrones en los quipus.
- Jean Paul Yrupailla Meza — referencias históricas y data histórica.

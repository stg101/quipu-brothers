# H-002 — Taxonomía estructural del corpus y auditoría forense anti-artefactos (Medium vs Large)

| Campo | Valor |
| --- | --- |
| **Estado** | 🟢 Validado |
| **Pregunta guía** | Nivel 1 / Nivel 3 |
| **Autor(es)** | Ricardo Yrupailla Meza (equipo Quipu Brothers) |
| **Fecha** | 2026-11-28 |
| **Edición del corpus** | Medium (`quipus.sqlite`) + Large (`quipus.sqlite`: `okr_khipu_main`, `okr_cord`, `okr_cord_cluster`, `okr_knot`, `okr_knot_cluster`) |
| **Quipus involucrados** | 587 fichas L1; 9 falsos positivos de aritmética/espaciado descartados en `Large`: `QU0568`, `QU0420`, `QU0377`, `QU0136`, `QU0386`, `QU0376`, `QU0112`, `QU0113`, `QU0434` (y por subgénero: `QU0389`, `QU0507`, `QU0150`, `QU0454`, `QU0548`) |
| **Uso de IA** | Antigravity (Google) y Claude Code (Anthropic): diseño de la taxonomía estructural reproducible y auditoría forense de tablas `large/quipus.sqlite` |

> Declarado también por componente en la tabla "Declaración de uso de IA" del [README](../../../../README.md) (bases, sección 9).

## Descripción del patrón

Para responder qué quipus son compatibles con el modelo de Huánuco (`QU1001`) sin caer en falsos positivos, construimos dos filtros reproducibles que transforman la búsqueda en el corpus:

1. **Taxonomía estructural en cascada (587 fichas L1 de Medium):** clasifica cada ficha con reglas explícitas y verificables, descartando el **64.6%** del corpus (379 fichas) antes de buscar protocolos tipo Huánuco:
   - **`fragmentario_escaso`** (`n_l1 < 12` o `< 60%` valores): **217** (37.0%).
   - **`seriado_cromatico`** (ciclo cromático repetido `k = 2..10` superando `HHI` y `lag_1`): **84** (14.3%) — separa quipus de tabla periódica como `QU0507` (`k=4`), `QU0150` (`k=7`) y `QU0454` (`k=6`).
   - **`tally_plano`** (`mediana ≤ 2`): **43** (7.3%) — separa censos/conteos planos como `QU0548` (`PE031`, mediana 1).
   - **`sumacion`** (cuerdas `T`/`okr_level < 0` o sumas adyacentes exactas recurrentes): **33** (5.6%) — separa quipus de sumación como `QU0389` (`UR166`).
   - **`no_seriado_plano`** (1 bloque sin partición): **2** (0.3%).
   - **`protocolo_multibloque`** (no-seriado con estructura multi-bloque): **208** (35.4%; **198** con `n_l1 ≥ 14`) — **aquí caen el modelo `QU1001` y los candidatos genuinos `QU0552`, `QU0184`, `QU0442`, `QU0051`**.

2. **Hallazgo forense crítico (`Medium` vs `Large`):** una búsqueda basada únicamente en `Small` o `Medium` promueve sistemáticamente **falsos positivos de "aritmética decimal (100% múltiplos de 10)" y "gaps grandes"** por dos artefactos documentables en `large/quipus.sqlite`:
   - **Rotura física masiva (`TERMINATION = 'B'` en `okr_cord`):** cuando se rompen 62–90% de las cuerdas, se pierden los nudos de unidades en el extremo inferior y el registro queda inflado de múltiplos de 10 (`QU0568`, `QU0386`, `QU0377`, `QU0136`, `QU0376`).
   - **Desplazamiento ×10 / incertidumbre documentada en `okr_khipu_main.NOTES`:** en `QU0420`, `QU0112`, `QU0113` y `QU0568`, las notas de los investigadores advierten explícitamente que no se puede distinguir el orden decimal o que un algoritmo añadió un cero extra.
   - **Semántica de `group_spacing_cm` en `okr_cord_cluster`:** en varios registros de Pereyra y Urton, `SPACING` almacena `END_POSITION - START_POSITION` (ancho del clúster) en lugar de la distancia vacía entre grupos consecutivos; el gap físico real debe verificarse con `next.START_POSITION - prev.END_POSITION`.

## Evidencia

Tablas derivadas en [`datos/taxonomia_corpus.csv`](./datos/taxonomia_corpus.csv) y [`datos/artefactos_descartados_large.csv`](./datos/artefactos_descartados_large.csv).

### Resumen de artefactos expuestos por `large/quipus.sqlite`

| Quipu | Alias | Señal engañosa en Medium | Diagnóstico forense en `large/quipus.sqlite` |
| --- | --- | --- | --- |
| `QU0568` | `PE052` | `100% m10`, `5/7` subs ajuste | **62% roto (`25/40 B`)**, solo nudos `S`; nota: *"cannot read the recorded values"* |
| `QU0386` | `UR162` | `100% m10`, cuotas grandes (`2000`, `4100`, `9980`) | **82% roto (`14/17 B`)**, `0` nudos `L`/`E` (`114 S`) |
| `QU0377` | `UR153` | `70% m10`, gap `6.0 cm` | **90% roto (`46/51 B`)**; gap real entre grupos `1.5 cm` |
| `QU0136` | `AS124DETAIL1` | `65% m10`, `5/5` subs, gap `9 cm` | **83% roto (`19/23 B`)** |
| `QU0376` | `UR152` | `73% m10`, gap `7.5 cm` | **62% roto (`15/24 B`)**, nota *"Break at 20.0 cm"*, gap real `1.0 cm` |
| `QU0420` | `UR197` | `63% m10`, `n=216` | Nota: *'"Analyze Values" algorithm... an extra zero has been added... uncertain'* |
| `QU0112` | `AS101-PART2` | `100% m10`, `u=30 (69%)` | Solo nudos `S`; nota de desplazamiento ×10 respecto a lectura Ascher |
| `QU0113` | `AS102` | `89% m10`, gap `19 cm` | Nota: *"only one cluster of single knots... all have been interpreted as in the 10's"* |
| `QU0434` | `UR211` | `99% m10` (`p=7.5e-81`), `n=95`, `90%` intacto | **`128/129` nudos son `TF` (*turfted knots*, valor=1)** recodificados por altura como potencias de 10 (`1120, 110, 10`) |

Por contraste, **`QU0442` (`UR219`, Ica)** fue verificado como **100% genuino** en `large` pese a tener solo nudos `S`: tiene `92%` de cuerdas intactas terminadas en `K` (`25–56 cm`) con alturas verticales consistentes (`100` a `8–9.5 cm`, `60` a `16.5–19 cm`), aunque en Ronda 3 fue reclasificado como inventario de unidades repetidas (`38×60`) y no protocolo jerárquico de planificación.

## Cómo reproducirlo

Desde la raíz del repositorio (con `medium/quipus.sqlite`, `large/quipus.sqlite` y `modelo-huanuco/` descargados):

```bash
python3 analisis/03_taxonomia_y_auditoria_large.py
python3 analisis/02_detector_planificacion.py
python3 analisis/06_variables_constructivas_large.py
```

## Controles e incertidumbre (¿no es azar?)

- Todas las reglas de la taxonomía se calibraron sobre quipus de control conocidos antes de ranquear candidatos (`QU1001` → `protocolo_multibloque`, `QU0389` → `sumacion`, `QU0507`/`QU0150`/`QU0454` → `seriado_cromatico`, `QU0548` → `tally_plano`).
- La auditoría forense en `large/quipus.sqlite` no depende de umbrales arbitrarios de puntuación sino de metadatos físicos directos (`TERMINATION`, posiciones verticales de `okr_knot_cluster` y `NOTES` de catalogadores).

## Siguientes pasos / notas

- Integrar obligatoriamente el filtro de integridad de `large` (`frac_broken <= 0.25` y ausencia de notas de lectura inválida) en toda búsqueda futura (Ronda 3 y demo final).

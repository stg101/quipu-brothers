# H-001 — Ordenamiento jerárquico de magnitudes en grupos OKR y límites estadísticos de la firma H6

| Campo | Valor |
| --- | --- |
| **Estado** | 🟢 Validado |
| **Pregunta guía** | Nivel 1 / Nivel 3 |
| **Autor(es)** | Ricardo Yrupailla Meza (equipo Quipu Brothers) |
| **Fecha** | 2026-11-28 |
| **Edición del corpus** | Medium (`quipus.sqlite`, 587 fichas con nivel 1) |
| **Quipus involucrados** | Corpus completo (587 fichas); destacados en 1A: `QU0465`, `QU0007`, `QU0462`, `QU0190`, `QU0191`, `QU0152`, `QU0544` |
| **Uso de IA** | Codex (OpenAI) y Antigravity (Google): diseño, implementación y validación de pruebas permutacionales (1 999 permutaciones), test de 360 plantillas y controles anti-artefacto |

> Declarado también por componente en la tabla "Declaración de uso de IA" del [README](../../../../README.md) (bases, sección 9).

## Descripción del patrón

Al buscar la firma de las **6 categorías locales** del Modelo de Huánuco (`QU1001`: `H6 = [360, 440, 240, 180, 40, 120]`, longitudes `(4, 2, 1, 4, 1, 3)`, alternancia cromática `A-B-A-B-A-B`) a lo largo de las 587 fichas de nivel 1 de Open Quipu Medium, distinguimos con pruebas nulas estrictas **qué regularidad sí es real** y **qué hipótesis no superan el azar**:

1. **Regularidad verificada (supera todos los controles de agrupación y tamaño):** En los grupos OKR consecutivos (`1A`), existe un exceso estadístico altamente significativo de secuencias compatibles con el perfil de magnitudes decrecientes/jerárquicas (`94` fichas observadas vs `54.6` esperadas por azar a `cos ≥ 0.92`, **`z = +7.54`, `p = 0.0005`**; `52` vs `22.1` a `cos ≥ 0.95`, **`z = +7.54`, `p = 0.0005`**). Este exceso **sobrevive al nulo estricto que permuta grupos completos intactos** (controlando el sesgo de "grupos más largos suman más"), **sobrevive usando promedios por cuerda** (`87` vs `53.7`, `p = 0.0005`) y **sobrevive corrección Bonferroni sobre los 39 contrastes primarios** (`p ≤ 0.00128`).
2. **Límites honestos demostrados (qué NO es una regularidad universal en el corpus):**
   - **Especificidad frente a las 360 permutaciones de `H6` (salvo reversa):** `H6` ocupa el puesto **7–8 de 360** (percentil 98.1%) en `1A` y **31–37 de 360** en `1B`, pero es **superado por la plantilla puramente monótona** `[440, 360, 240, 180, 120, 40]` (`61` vs `52` fichas a `cos ≥ 0.95`, `102` vs `94` a `cos ≥ 0.92`). Por tanto, la regularidad masiva del corpus es el **ordenamiento jerárquico de magnitudes entre grupos**, no la proporción exacta única de Huánuco.
   - **Perfil medio fiel por cuerda (`H6_avg = [90, 220, 240, 45, 40, 40]`):** sin exceso (`p = 0.425` / `0.296` en `1A`; `p = 0.547` / `0.480` en `1B`).
   - **Alternancia estricta bicolor `A-B-A-B-A-B` de `(4,2,1,4,1,3)`:** 62 fichas presentan alguna ventana bicolor de 6 corridas, pero ninguna logra distancia `L1 < 4`.
   - **Seriación cromática/estructural de periodo 6 (`1C`):** sin señal contra `H6` (`26` obs vs `34.1` esperadas, `p = 0.988`).
   - **Frecuencia global del número 6:** sin preferencia robusta al controlar conglomerados intra-ficha (`n_groups = 6`: `p = 0.178`; `group_size = 6`: `p = 0.187`; `n_color_runs = 6`: `p = 0.690`). Un ajuste Poisson ingenuo da falsamente `p ~ 1e-9` por ignorar la dependencia intra-ficha (bondad de ajuste rechazada, `p = 1.4e-13`).
   - **Partición macro 50/50 y coseno plano sobre 15 cuerdas (`P15`):** descartados como discriminadores porque el 50/50 aparece por azar en **83.3%** de las fichas al permutar grupos y el coseno log sobre `P15` satura (media nula `0.921`, p95 `0.982`).

## Evidencia

Tabla derivada completa en [`datos/resumen_controles_nulos.csv`](./datos/resumen_controles_nulos.csv). Resumen de los contrastes clave (1 999 permutaciones, semilla `2026112802`):

| Contraste | Métrica / Umbral | Observado | Esperado (nulo) | `p` empírico | `z` | Veredicto |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| 1A (grupos OKR intactos vs `H6_sum`) | Fichas `cos ≥ 0.92` | 94 | 54.65 | **0.0005** | **+7.54** | 🟢 Sobrevive Bonferroni (39 tests) |
| 1A (grupos OKR intactos vs `H6_sum`) | Fichas `cos ≥ 0.95` | 52 | 22.09 | **0.0005** | **+7.54** | 🟢 Sobrevive Bonferroni (39 tests) |
| 1A (promedios por cuerda vs `H6_sum`) | Fichas `cos ≥ 0.95` | 49 | 21.34 | **0.0005** | **+6.96** | 🟢 No es sesgo de tamaño de grupo |
| 1A (promedios vs `H6_avg` fiel) | Fichas `cos ≥ 0.95` | 22 | 19.56 | 0.2955 | +0.64 | ⚪ Sin exceso |
| 1B (bloques cromáticos intactos vs `H6_sum`) | Fichas `cos ≥ 0.95` | 45 | 30.53 | 0.0020 | +3.06 | 🟡 Exceso nominal (no pasa Bonferroni39) |
| 1C (seriación periodo 6 vs `H6`) | Fichas `cos ≥ 0.92` | 26 | 34.06 | 0.9880 | -2.08 | ⚪ Descartado |
| Especificidad 360 órdenes (1A, `cos ≥ 0.95`) | Puesto de `H6` | 7–8 / 360 (52) | Monótona: #1 (61) | 0.0222 (cola) | — | 🟡 Familia jerárquica, no exclusiva de `H6` |
| Preferencia por el número `6` | `n_groups` / `size` / `runs` | 38 / 629 / 22 | 33.0 / 559.0 / 23.7 | 0.178 / 0.187 / 0.690 | — | ⚪ Sin exceso robusto |
| Cruce `cos ≥ 0.95` × `cuotas ≥ 80%` | Fichas (estratificado `n_l1`) | 1 | 2.65 | 0.9585 | — | ⚪ Independientes a escala global |

## Cómo reproducirlo

Desde la raíz del repositorio (con el corpus descargado en `recursos/oficiales/data/medium/quipus.sqlite`):

```bash
python3 analisis/01_controles_nulos_h6.py
```

Genera el reporte completo y el JSON verificable en `/tmp/quipu-analisis/01_controles_nulos_h6.md` y `.json`.

## Controles e incertidumbre (¿no es azar?)

- **Alcance de los descartes:** un control sin exceso limita la hipótesis operacional y el universo evaluados; no demuestra inexistencia de un género raro ni refuta la interpretación etnohistórica completa. Que el perfil monótono encuentre más fichas tampoco demuestra que ninguna ficha pueda pertenecer al género de Huánuco. El perfil H6 de este script sí coincide con los rangos del documento detallado; la discrepancia de referencia detectada en el script 14 se audita por separado.

- Se conserva estrictamente `NULL ≠ 0` en `total_value` y `group_spacing_cm`; los valores ausentes y `okr_group_id = 0` actúan como barreras fijas.
- El nulo de permutación de grupos transporta intactos suma observada, tamaño y cobertura del grupo (en `1B` vuelve a fusionar colores adyacentes iguales tras permutar para no fabricar fronteras falsas).
- Toda selección de ventana y dirección (`fwd`/`rev`) se repite dentro de cada una de las 1 999 realizaciones nulas.
- El corpus arqueológico no es una muestra aleatoria independiente del Tahuantinsuyo; las inferencias describen regularidades verificables dentro del corpus Open Quipu, no una ley universal demostrada sin evidencia externa.

## Siguientes pasos / notas

- Este hallazgo fundamenta el cambio de estrategia hacia la **búsqueda combinada del género de planificación** (taxonomía anti-artefactos en [`H-002`](../H-002-taxonomia-y-auditoria-medium-vs-large/README.md) y candidatos verificados en [`H-003`](../H-003-qu0552-y-top5-genero-planificacion/README.md)).

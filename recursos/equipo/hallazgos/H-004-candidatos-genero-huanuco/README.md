# H-004 — Top 5 candidatos arqueológicos al género del modelo de Huánuco

| Campo | Valor |
| --- | --- |
| **Estado** | 🟢 Validado |
| **Pregunta guía** | Nivel 2 (con sustento de Nivel 1 y 3) |
| **Autor(es)** | Quipu Brothers (con apoyo de Antigravity / Gemini) |
| **Fecha** | 2026-11-28 |
| **Edición del corpus** | Medium / Large (`quipu` y `cord`, 588 fichas KH con cuerdas) |
| **Quipus involucrados** | `QU0168` (`KH0172`), `QU0150` (`KH0154`), `QU0112` (`KH0115`), `QU0365` (`KH0381`), `QU0568` (`KH0583`) |
| **Uso de IA** | Antigravity (Gemini): puntuación multi-criterio transparente sobre 6 rasgos del modelo de Huánuco e inspección cuerda por cuerda de los candidatos. |

## Descripción del patrón

Para responder a la **Pregunta 2** (*¿cuáles son los cinco quipus arqueológicos que mejor representan el género del modelo etnohistórico y qué evidencias los sustentan?*), definimos una **rúbrica transparente de 6 rasgos** directamente derivados de `QU1001` (Huánuco) antes de inspeccionar candidatos individuales:

1. **Género decimal (`H-002`):** alta proporción de múltiplos de 10 y 20 (Huánuco: 96.2%).
2. **Dualidad en dos mitades (`H-003`):** corte físico en límite de grupo cercano a 50/50 (Huánuco: 2 000 vs 1 880 → desvío 1.5%).
3. **Simetría de pares / bloques repetidos:** pares iguales adyacentes o de suma constante (Huánuco: `400,400`, `150,150`, `200,200`, `500,500`, `120,60,120,60`).
4. **Subdivisión estructurada / repetición cromática:** grupos repetidos con motivo cromático consistente o sub-bloques categóricos.
5. **Subsidiarias o separación física por espaciado:** presencia de cuerdas de nivel `≥ 2` (`okr_level > 1`) o saltos claros en `group_spacing_cm`.
6. **Cobertura verificable:** alta proporción de cuerdas con `total_value` disponible (sin imputar ceros).

## Evidencia — Los 5 candidatos priorizados

### 1. `QU0168 / KH0172` (Pachacamac) — Paralelo estructural más cercano a Huánuco
- **Escala y género:** `65` cuerdas en `32` grupos, suma total **`3 846`** (Huánuco: **`3 880`**), **`84%` múltiplos de 10** (`66%` múltiplos de 20).
- **Bloque 1 (`G1–G3`) = `2 000` exactos:**
  - `G1`: `[160, 350, 160, 330]` (`510 + 490 = 1 000`)
  - `G2`: `[140, 360]` (`500`)
  - `G3`: `[140, 360]` (`500`) → seguido de espaciado `1.0 cm` (doble del `0.5 cm` interno).
- **Bloque 2 (`G4–G32`) = `1 846` (objetivo ~2 000):**
  - 28 pares de 2 cuerdas divididos en dos sub-bloques por una cuerda divisora vacía (`G18`) y espaciado `1.5 cm`: `G4–G17` suma `950` (1 valor faltante ≈ 50 → ~1 000) y `G19–G32` suma `896` (2 valores faltantes ≈ 50 c/u → ~1 000).
  - Alternancia cromática regular por pares: `B:BB:GG W` vs `B B`.
- **Límite honesto:** no tiene subsidiarias (`okr_level > 1`), a diferencia de Huánuco (que tiene 2).

### 2. `QU0150 / KH0154` (Ica) — Planificación decimal con pares gemelos y plantilla cromática idéntica
- **Escala y género:** `35/35` cuerdas completas (100% cobertura), suma **`4 354`**, **`77%` múltiplos de 10**, `5` grupos de `7` cuerdas.
- **Plantilla cromática idéntica en los 5 grupos:** `CB, VG, LB, LB, G, EB|W, LB|W`.
- **Pares gemelos en cada grupo:** inicio y cierre de cada grupo repiten valores exactos (`60,60 ... 160,160`; `90,90 ... 220,220`; `50,50 ... 120,120`; `450,450 ... 110,110`; `75,76 ... 183,183`).
- **Balance dual:** corte entre `G3` y `G4` divide `2 443` vs `1 911` (desvío 6.1%), con espaciados crecientes (`3.5 cm`, `8.5 cm`, `11 cm`).

### 3. `QU0112 / KH0115` (Pachacamac) — Planificación decimal 100% + subsidiarias moduladoras
- **Género y subsidiarias:** `16` cuerdas de nivel 1 (**100% múltiplos de 10**) + `12` padres con **subsidiarias decimales** (`[+20], [+30], [+40], [+50], [+60]`), muy cercano a las subsidiarias moduladoras de Huánuco (`150[+10]`, `150[+20]`).
- **Estructura duplicada:** `G1` tiene 3 sub-bloques cromáticos de 4 cuerdas (`LB`, `W`, `LB:W`); `G2` (`60[+40], 60[+40], 120[+60], 60[+40]`, suma `300`) es **exactamente `2×`** el primer sub-bloque `LB` (`30[+20], 30[+20], 70[+50], 30[+20]`), separado por un espaciado de `20 cm`.

### 4. `QU0365 / KH0381` — Dualidad exacta en 3 bloques monocromáticos + subsidiarias
- **Estructura:** `24` cuerdas en `3` grupos de `8` cuerdas, cada grupo de un solo color (`AB:W`, `MB:W`, `HB`), `75%` múltiplos de 10, suma `1 216`.
- **Dualidad exacta:** `G1 = 622` vs `G2 + G3 = 300 + 294 = 594` (**51.2% / 48.8%**, desvío `1.2%`), con subsidiarias pequeñas de ajuste (`23[+2,1,1,1]`, `11[+1,1]`).

### 5. `QU0568 / KH0583` — Planificación decimal 100% + dualidad ±1.7% + subsidiarias decimales
- **Estructura:** `40` cuerdas (`34` positivas, **100% múltiplos de 10**, `59%` múltiplos de 20), suma **`1 200`**, corte dual dentro de `±1.7%`, y `7` padres con subsidiarias decimales `[+10]`.

## Cómo reproducirlo

Consultar las fichas anteriores directamente en `medium/quipus.sqlite` o `large/quipus.sqlite`:

```sql
SELECT quipu_id, record_index, okr_group_id, recorded_order,
       okr_level, parent_cord_id, total_value, color_pattern, group_spacing_cm
FROM cord
WHERE quipu_id IN ('QU0168', 'QU0150', 'QU0112', 'QU0365', 'QU0568')
ORDER BY quipu_id, record_index, okr_level, recorded_order;
```

## Controles e incertidumbre (¿no es azar?)

### Pruebas estadísticas individuales por candidato (5 000 permutaciones, semilla `27112026`)
- **`QU0168 / KH0172` (Pachacamac):** al permutar el orden de sus 32 grupos, la probabilidad de obtener un prefijo exacto de **`2 000`** es **`p = 0.0074`** (`36/5000`), y de que los 3 bloques mayores (`1000, 500, 500`) queden contiguos formando `2 000` es **`p = 0.0066`** (`32/5000`).
- **`QU0150 / KH0154` (Ica):** al permutar sus 35 valores, la probabilidad de que los 5/5 grupos de 7 cuerdas mantengan pares gemelos simultáneos al inicio y al cierre es **`p = 0.0002`** (`0/5000`).
- **`QU0365 / KH0381`:** correlación posicional entre sus 3 grupos monocromáticos de 8 cuerdas (`6` posiciones compartidas): `r12 = 0.989`, `r13 = 0.994`, `r23 = 0.965` (`meanR = 0.983`), **`p = 0.0018`** (5 000 permutaciones de posición).

### Validación de las 6 categorías locales de Huánuco (`[360, 440, 240, 180, 40, 120]`) dentro del género decimal (`H-002`)
- Al buscar ventanas de 6 grupos consecutivos con similitud `≥ 0.80` respecto del vector de las 6 categorías locales de Huánuco dentro de los **91 quipus del género de planificación decimal**:
  - **Observado:** **`10` quipus** (incluyendo `QU0120` Ica, `QU0489` Incahuasi, `QU0431` Pachacamac, y dos de nuestros candidatos top: **`QU0568`** con `sim = 0.829` y **`QU0168`** con `sim = 0.821`).
  - **Control nulo** (500 permutaciones del orden de grupos dentro de los mismos 91 quipus): promedio **`2.6` quipus**, **`p = 0.0020`**.

- **Límite metodológico importante:** seleccionar el Top 5 entre 588 fichas introduce selección múltiple; por ello estos 5 quipus se presentan como **candidatos arqueológicos priorizados con evidencia estadística y estructural explicable** para inspección del jurado y especialistas, no como prueba cerrada de parentesco histórico directo con los chupaychos de Huánuco.

## Siguientes pasos / notas

- Revisar en equipo si alguno de los 5 lugares debería reservarse a un representante de la plantilla panregional de 6 categorías (`H-001`, p. ej. `QU0061` o `QU0312`) o mantener los 5 enfocados en el género de planificación estatal decimal.
- Ejecutar una prueba de permutación específica sobre `QU0168` (probabilidad de obtener `2 000 + 1 846` con bloque inicial exacto de `1000 + 500 + 500` al permutar sus grupos).

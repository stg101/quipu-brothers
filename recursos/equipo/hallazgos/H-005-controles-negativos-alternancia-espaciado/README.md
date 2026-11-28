# H-005 — Controles negativos: alternancia simple 2-colores (`A-B-A-B-A-B`) y corte de 3 bloques solo por espaciado

| Campo | Valor |
| --- | --- |
| **Estado** | ⚪ Descartado |
| **Pregunta guía** | Nivel 3 (controles e incertidumbre) |
| **Autor(es)** | Quipu Brothers (con apoyo de Antigravity / Gemini) |
| **Fecha** | 2026-11-28 |
| **Edición del corpus** | Medium / Large (`cord`, 588 fichas KH) |
| **Quipus involucrados** | Corpus completo (`588` fichas KH evaluadas) |
| **Uso de IA** | Antigravity (Gemini): implementación de pruebas nulas de permutación de colores y segmentación automática por `group_spacing_cm`. |

## Descripción del patrón

Siguiendo la regla de transparencia de las bases y del repositorio (*no forzar los datos a coincidir y registrar también lo que se descarta*), probamos dos hipótesis literales inspiradas en la apariencia visual del modelo reconstruido de Huánuco (`QU1001`):

1. **Alternancia simple de 2 colores en 6 rachas (`A-B-A-B-A-B`):** en `huanuco.sqlite`, las 6 categorías locales alternan exactamente dos colores (`AB` y `W`) en 6 rachas contiguas de longitudes `[4, 2, 1, 4, 1, 3]`. Probamos si ventanas `A-B-A-B-A-B` de `≥ 8` cuerdas ocurren más de lo esperado al azar en el corpus.
2. **Segmentación en 3 macro-bloques solo por `group_spacing_cm`:** en el diagrama de Huánuco hay grandes espacios entre Bloque Estatal, Bloque Local y Cola (`500+500`). Probamos si cortar cada quipu en saltos de espaciado (`≥ max(3 cm, 1.5 × mediana)`) reproduce 3 bloques con proporciones cercanas a `[1500, 1380, 1000]`.

**Ambas hipótesis se descartan como reglas generales del corpus.**

## Evidencia

1. **Alternancia 2-colores `A-B-A-B-A-B` (`≥ 8` cuerdas):**
   - Observado en el corpus: **`712`** ventanas en `96` fichas.
   - Control nulo (200 permutaciones de colores dentro de cada ficha, conservando posiciones sin color): promedio **`946.8`** ventanas en `141.0` fichas.
   - **`p = 1.0000`** (la alternancia simple de 2 colores es **menos** frecuente que el azar, porque los quipus arqueológicos agrupan rachas más largas o repiten motivos multicolores complejos entre grupos paralelos, como en `QU0150`).
2. **Corte automático de 3 macro-bloques por `group_spacing_cm`:**
   - Fichas que se parten naturalmente en 3 macro-bloques con `gap ≥ max(3 cm, 1.5 × mediana)`: `46`.
   - Fichas con valores completos positivos y similitud `≥ 0.85` respecto de `[1500, 1380, 1000]`: **`0` de `46`**.

## Cómo reproducirlo

- **Test 1:** colapsar las secuencias `color_pattern` (con `color_status = 'complete'`) de nivel 1 por ficha KH en rachas contiguas, contar ventanas de 6 rachas `A-B-A-B-A-B` con suma de longitudes `≥ 8`, y comparar contra 200 permutaciones in-place de los colores completos dentro de cada ficha (semilla `27112026`).
- **Test 2:** para cada ficha con `≥ 3` grupos físicos y `≥ 2` espaciados internos positivos, cortar en `group_spacing_cm >= max(3.0, 1.5 * mediana)`, filtrar los que producen exactamente 3 bloques completos positivos y medir `1 - L1_prop(sumas, [1500, 1380, 1000]) / 2`.

## Controles e incertidumbre (¿no es azar?)

- Estos dos resultados negativos son esenciales para la **Pregunta 3**: demuestran que nuestro pipeline **sí rechaza hipótesis plausibles cuando no superan controles nulos**, evitando el sesgo de confirmación y concentrando el análisis en señales que sí resisten permutaciones (`H-001`, `H-002`, `H-003`).

## Siguientes pasos / notas

- Mantener este registro visible en la documentación y en el pitch como prueba de rigor metodológico.

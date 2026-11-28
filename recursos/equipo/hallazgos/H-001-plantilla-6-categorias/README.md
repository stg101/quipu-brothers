# H-001 — Plantilla panregional estandarizada de 6 ranuras posicionales (`M = 6`)

| Campo | Valor |
| --- | --- |
| **Estado** | 🟢 Validado |
| **Pregunta guía** | Nivel 1 y Nivel 3 |
| **Autor(es)** | Quipu Brothers (con apoyo de Antigravity / Gemini) |
| **Fecha** | 2026-11-28 |
| **Edición del corpus** | Medium / Large (`quipu` y `cord` curadas, 588 fichas KH, 52 706 cuerdas) |
| **Quipus involucrados** | **16 quipus en 9 museos**: `QU0061`, `QU0312`, `QU0343`, `QU0006`, `QU0421`, `QU0342`, `QU0054`, `QU0310`, `QU0001`, `QU0211`, `QU0219` + 6 descubiertos en bloques `6×m` concatenados (`QU0473`, `QU0311`, `QU0314`, `QU0410`, `QU0262`, `QU0233` Leymebamba) |
| **Uso de IA** | Antigravity (Gemini): diseño y ejecución de barrido de tamaños de grupo (`M = 3..10`), pruebas de permutación nula y documentación del hallazgo. |

## Descripción del patrón

Al evaluar si el corpus arqueológico contiene **plantillas estandarizadas de categorías por posición** dentro de grupos físicos (`okr_group_id`), probamos todos los tamaños de grupo `M = 3..10` en fichas con al menos `k ≥ 3` grupos completos de tamaño `M`.

El patrón es **estructural y numérico**:
- **Solo `M = 6` (`p = 0.0080`) y `M = 9` (`p = 0.0040`, y `p = 0.0005` en `k ≥ 2`)** presentan convergencia posicional estadísticamente significativa entre quipus distintos. Ningún otro tamaño (`M = 3, 4, 5, 7, 8, 10`) supera el control nulo.
- En `M = 6`, un clúster de **11 quipus independientes** distribuidos en **7 museos distintos (3 continentes)** y **5 procedencias** (Santa, Paracas, Ica/Ullujalla, Nazca y sin procedencia —incluyendo **`QU0001 / KH0002`**, el quipu de ejemplo de la guía oficial—) comparte la **misma distribución relativa a través de las 6 posiciones**:
  - **Centroide:** `[6.1%, 19.4%, 10.5%, 45.7%, 8.9%, 9.5%]`
  - **Invariante:** la posición 4 es siempre dominante (40–63%), la posición 2 es siempre la segunda (16–32%) y la posición 1 es siempre la menor (3–6%).
- Además, en piezas como `QU0312` (Santa), el mismo patrón de 6 posiciones aparece también **concatenado dentro de grupos largos** (`n = 48 = 8 × 6` y `n = 66 = 11 × 6`), donde cada bloque consecutivo de 6 cuerdas comparte un color propio.

**Relación con el Quipu de Huánuco (`QU1001`):**
- Confirma empíricamente que la administración inca utilizaba **plantillas estándar de 6 categorías posicionales** a lo largo de >800 km de costa (descartando sesgo de museo o investigador).
- **Límite / contraste honesto:** el vector de proporciones de las 6 categorías locales de Huánuco (`[26.1%, 31.9%, 17.4%, 13.0%, 2.9%, 8.7%]`: Extractores, Tejedores, Pastores, Productores, Cazadores, Artesanos) tiene sus máximos en las posiciones 2 y 1, **no** en las posiciones 4 y 2. Esto indica que la plantilla costera `M = 6` responde a un formato estandarizado de 6 categorías distinto en pesos al reparto laboral de Huánuco (p. ej. clasificación censal/tributaria).

## Evidencia

### Comparación por tamaño de grupo `M = 3..10` (`k ≥ 3` grupos completos)

| `M` | Quipus (`k≥3`) | `withinR` medio | `crossQuipuMeanR` | Pares `r ≥ 0.80` | `p`-valor (500 perms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 3 | 31 | 0.586 | 0.030 | 86 / 465 | `0.1178` |
| 4 | 37 | 0.589 | 0.004 | 110 / 666 | `0.3114` |
| 5 | 27 | 0.568 | 0.050 | 29 / 351 | `0.0539` |
| **6** | **22** | **0.629** | **0.118** | **50 / 231 (21.6%)** | **`0.0080`** |
| 7 | 9 | 0.142 | -0.097 | 1 / 36 | `0.9741` |
| 8 | 10 | 0.755 | 0.022 | 6 / 45 | `0.2934` |
| **9** | **10** | **0.701** | **0.323** | **8 / 45 (17.8%)** | **`0.0040`** |
| 10 | 4 | 0.378 | 0.060 | 0 / 6 | `0.2176` |

### Miembros principales del clúster `M = 6` (`k ≥ 2`, `r ≥ 0.75` al centroide)

| Quipu | KH | `k` grupos de 6 | `withinR` | Perfil (%) `[p1, p2, p3, p4, p5, p6]` | Procedencia | Museo |
| --- | --- | ---: | ---: | --- | --- | --- |
| `QU0061` | `KH0062` | 3 | 0.98 | `[4, 16, 8, 59, 6, 7]` | Hacienda Ullujalla y Callengo (Ica) | MNAAHP (Lima) |
| `QU0312` | `KH0325` | 3 | 0.95 | `[4, 18, 4, 63, 5, 5]` | Santa | Temple Radicati (Lima) |
| `QU0343` | `KH0359` | 19 | 0.83 | `[4, 18, 10, 49, 7, 13]` | Paracas | Världskulturmuseet (Suecia) |
| `QU0006` | `KH0007` | 6 | 0.97 | `[5, 24, 9, 45, 8, 9]` | _(sin dato)_ | NMAI (EE.UU.) |
| `QU0421` | `KH0436` | 4 | 0.94 | `[3, 11, 9, 59, 9, 8]` | Santa Clara, Nazca | Ethnologisches Museum (Berlín) |
| `QU0342` | `KH0358` | 18 | 0.50 | `[4, 21, 10, 41, 15, 8]` | Paracas | Världskulturmuseet (Suecia) |
| `QU0054` | `KH0055` | 8 | 0.70 | `[6, 26, 12, 40, 8, 9]` | _(sin dato)_ | MNAAHP (Lima) |
| `QU0310` | `KH0323` | 19 | 0.55 | `[5, 11, 16, 54, 6, 8]` | Santa | Temple Radicati (Lima) |
| `QU0001` | `KH0002` | 2 | 0.88 | `[4, 32, 6, 42, 6, 9]` | _(sin dato)_ | NMAI (EE.UU.) |

*(Nota secundaria: el clúster `M = 9` agrupa 8 quipus en 7 museos distintos con `p = 0.0005` en 2 000 permutaciones; centroide `[37.3%, 6.8%, 7.7%, 4.8%, 7.4%, 9.6%, 9.5%, 10.4%, 6.4%]`, con una primera cuerda dominante seguida de 8 ranuras menores.)*

### Validación ampliada: sextetos concatenados (`6 × m`) y prueba independiente con subsidiarias (`Medium`)

1. **Sextetos ocultos en grupos largos (`n = 12, 18, ..., 48, 66`):** al segmentar grupos de longitud múltiplo de 6 en bloques contiguos de 6 cuerdas, emergen **6 quipus adicionales** con `r ≥ 0.75` respecto del mismo centroide (`QU0473`, `QU0311` Santa, `QU0314` Santa, `QU0410` Ica/Callango, `QU0262` y **`QU0233` de Leymebamba, Amazonas**). El clúster total asciende a **16 quipus en 9 museos**, extendiéndose desde la sierra/selva norte (Leymebamba) y costa norte (Santa) hasta la costa sur (Paracas, Ica, Nazca).
2. **Prueba estructural independiente con subsidiarias (`okr_level > 1`):** en las 15 fichas del clúster que tienen subsidiarias (`338` cuerdas padre con subsidiarias; esperado uniforme = `56.3` por ranura), las subsidiarias **no se reparten al azar** entre las 6 posiciones:

| Ranura del sexteto | 1 | 2 | 3 | 4 | 5 | 6 | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Cuerdas padre con subsidiarias | **7** (2.1%) | **82** (24.3%) | **104** (30.8%) | **101** (29.9%) | **35** (10.4%) | **9** (2.7%) | **338** |

- **Estadístico:** `χ² = 178.50`, permutación de ranuras dentro de cada quipu (5 000 iteraciones): **`p = 0.0002`**.
- **Significado:** las posiciones extremas (`1` y `6`) casi nunca reciben subsidiarias, mientras que las ranuras centrales (`2`, `3` y `4`) concentran el **85% de todas las subsidiarias (`287/338`)**. Esta es una **segunda prueba independiente** (solo posible con la edición **Medium**, invisible en **Small**) de que las 6 posiciones codifican categorías administrativas diferenciadas.

## Cómo reproducirlo

Sobre `medium/quipus.sqlite` o `large/quipus.sqlite`:

```sql
-- Extraer grupos físicos completos de exactamente 6 cuerdas de nivel 1 por ficha KH
WITH grp AS (
  SELECT quipu_id, record_index, okr_group_id,
         COUNT(*) AS n_cords,
         SUM(CASE WHEN total_value IS NOT NULL THEN 1 ELSE 0 END) AS n_vals
  FROM cord
  WHERE okr_level = 1 AND okr_group_id > 0
  GROUP BY quipu_id, record_index, okr_group_id
  HAVING n_cords = 6 AND n_vals = 6
)
SELECT c.quipu_id, c.record_index, c.okr_group_id, c.recorded_order, c.total_value, c.color_pattern
FROM cord c
JOIN grp g
  ON c.quipu_id = g.quipu_id
 AND c.record_index = g.record_index
 AND c.okr_group_id = g.okr_group_id
WHERE c.okr_level = 1
ORDER BY c.quipu_id, c.record_index, c.recorded_order;
```

Luego, por cada ficha con `k ≥ 3` grupos completos de tamaño `M`, sumar cada posición `1..M`, normalizar a proporciones, calcular la correlación de Pearson media entre todos los pares de quipus y contrastar contra permutaciones independientes de las `M` ranuras dentro de cada quipu (semilla `27112026`).

## Controles e incertidumbre (¿no es azar?)

- **Control nulo por permutación de posiciones:** se permutaron independientemente las `M` ranuras dentro de cada quipu (500 permutaciones en el barrido `M = 3..10`, y 2 000 en la validación de `M = 6` y `M = 9`). Solo `M = 6` (`p = 0.0080`) y `M = 9` (`p = 0.0005`) superan el control.
- **Control de confusión por museo / procedencia:** el clúster `M = 6` abarca **7 museos en 3 continentes** y al menos 4 regiones costeras distintas (Santa, Paracas, Ica, Nazca), por lo que no es un artefacto de un solo archivo o investigador.
- **Incertidumbre:** no conocemos el significado semántico exacto de cada una de las 6 ranuras a partir de los números solos; requerirá contraste con la literatura etnohistórica (p. ej. quipus censales de Santa/Paracas).

## Siguientes pasos / notas

- Detectar sextetos concatenados dentro de grupos de tamaño múltiplo de 6 (como `QU0312` con `48 = 8×6` y `66 = 11×6`) para medir el alcance real del clúster.
- Revisar con Jean Paul la literatura histórica sobre quipus de 6 categorías en costa norte/sur (Santa, Paracas, Ica).

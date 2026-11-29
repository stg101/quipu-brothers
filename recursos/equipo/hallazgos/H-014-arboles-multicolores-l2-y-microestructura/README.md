# H-014 — Árboles contables multicolores (`Padre L1 = ∑ Hijas L2`, Bonferroni-186), acoplamiento `Color–Cuota` anti-Simpson y cuartetos `ABAB`

| Campo | Valor |
| --- | --- |
| **ID** | `H-014` |
| **Estado** | 🟢 Validado (re-validado con Bonferroni-186 y control anti-Simpson) |
| **Pregunta guía** | Nivel 1 y Nivel 3 |
| **Autor(es)** | David Yrupailla Meza (exploración inicial) · Ricardo Yrupailla Meza (re-validación estricta y consolidación) |
| **Fecha** | 2026-11-28 |
| **Corpus / edición** | Open Quipu **Large** (`large/quipus.sqlite`, universo limpio `U1 = 373` fichas con `n_l1 >= 10`, `frac_broken <= 0.25` y sin los 9 artefactos de `H-002`; `NULL != 0`) |
| **Script reproducible** | [`analisis/19_m6_topcords_arboles_y_constructivo.py`](../../../../analisis/19_m6_topcords_arboles_y_constructivo.py) |
| **Uso de IA** | Antigravity / Gemini (Google): exploración inicial de desgloses multicolores, barrido completo con `20 000` permutaciones y corrección Bonferroni sobre las `186` fichas evaluables, prueba pareada anti-Simpson de `Color–Cuota` y permutación intra-grupo real para cuartetos `ABAB`. |

> Declarado por componente en la tabla "Declaración de uso de IA" del [README](../../../../README.md) (bases, sección 9).

## Resumen

Al extender la auditoría de subsidiarias de [`H-008`](../H-008-reconciliacion-contable-y-partida-doble/README.md) (donde `QU0270` era el único caso *monocromático* de `Padre = ∑ Hijas`) para permitir que cada hija cambie de color —como ocurre en el **`80.35%`** (`10 168 / 12 654`) de todos los pares padre–subsidiaria limpios—, y al someter cada hallazgo a **corrección múltiple Bonferroni** y controles **anti-Simpson**, se verifican tres regularidades microestructurales:

1. **Desgloses exactos `Padre L1 = ∑ Hijas L2` tras Bonferroni sobre las `186` fichas elegibles (`20 000` permutaciones):**
   - **Único árbol contable multi-hija verificado tras Bonferroni — `QU0333` (`UR113`, Nazca):** **`16 / 70` cuerdas padre con `≥ 2` subsidiarias multicolores** igualan exactamente la suma de todas sus hijas directas (`19 / 102` incluyendo `1` hija; p. ej. `#71 GB = 8 == [2+1+1+4]`, `#74 RB = 11 == [1+1+1+2+2+4]`, `#152 RB = 54 == [3+10+1+10+30]`, `#160 RB = 32 == [1+3+12+2+11+3]`). Tanto la prueba global como la restringida exclusivamente a multi-hija (`≥ 2` hijas) alcanzan `p = 0.00005` (**`Bonf-186 = 0.0093`**).
   - **Espejos exactos `1-a-1` verificados tras Bonferroni (`L1 == 1 hija L2`):** **`QU0246`** (`UR017`, Leymebamba: `15 / 22` espejos exactos, `0` multi-hija, `p = 0.00005`, **`Bonf-186 = 0.0093`**) y **`QU0427`** (`UR204`: `6 / 15` exactos, solo `1` multi-hija `#4 W = 17 == [3+14]`, `p = 0.00005`, **`Bonf-186 = 0.0093`**).
   - **Límite jerárquico y descartes honestos:** en el escalón `L2 → L3`, solo **`2 / 135` (`1.5%`)** de las subsidiarias `L2` con `≥ 2` hijas `L3` cumplen `L2 == ∑ L3` (el mecanismo de partición no es recursivo). Además, tras aplicar Bonferroni-186 se **descartan como no concluyentes** los candidatos nominales `QU0316` (`18` coincidencias triviales tipo `1 == [0+...+1+0]`, `p_all_l1 = 0.051`, `Bonf_multi = 0.065`), `QU0142` (`Bonf = 0.242`, `0` multi-hija), `QU0250` (`Bonf = 0.781`, `0` multi-hija) y `QU0276` (`Bonf = 1.000`, `0` multi-hija).

2. **Acoplamiento intra-grupo `Color–Cuota` verificado sin Paradoja de Simpson:**
   - Para evitar sesgo de agregación entre grupos heterogéneos, medimos la **diferencia pareada estrictamente dentro de cada grupo multicolor** (`% valores iguales en pares adyacentes del mismo color − % en pares de distinto color`):
     - **Por grupo (`N = 898` grupos mixtos en `U1`):** media **`+2.28` puntos porcentuales** (`200` grupos positivos vs `138` negativos, sign-test **`p = 4.40 × 10⁻⁴`**).
     - **Por quipu (`N = 217` quipus, cada pieza vota una sola vez):** media **`+1.69` puntos** (`75` positivos vs `54` negativos, sign-test **`p = 0.0389`**).

3. **Cuartetos periódicos `A, B, A, B` (`A ≠ B`) intra-grupo (permutación real intra-grupo, `1 000` réplicas):**
   - Evaluados preservando exactamente los huecos `NULL` dentro de cada grupo físico en `U1`:
     - **Todos los valores positivos (`v > 0`):** **`98`** cuartetos en `38` fichas vs **`67.2`** esperados al azar (**`p = 0.0030`**).
     - **Solo no triviales (`max(A, B) >= 10`):** **`33`** cuartetos en `12` fichas vs **`18.5`** esperados al azar (**`p = 0.0030`**).

## Evidencia cuantitativa

Tabla completa de los `10` candidatos evaluados a `20 000` permutaciones en [`datos/arboles_l1_l2_bonferroni.csv`](./datos/arboles_l1_l2_bonferroni.csv).

| Ficha | Alias | Procedencia | Exactos / Padres | Multi-hija (`≥2`) | `p_perm` (`20k`) | `Bonf-186` | `Bonf-186` (solo multi) | Clasificación honesta |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| **`QU0333#1`** | `UR113` | Nazca | `19 / 102` | **`16 / 70`** | `0.00005` | **`0.0093`** | **`0.0093`** | 🟢 Árbol multi-hija multicolor |
| **`QU0246#1`** | `UR017` | Leymebamba | `15 / 22` | `0 / 1` | `0.00005` | **`0.0093`** | `1.0000` | 🟢 Espejo exacto `1-a-1` (`L1 == L2`) |
| **`QU0427#1`** | `UR204` | _(s.p.)_ | `6 / 15` | `1 / 5` | `0.00005` | **`0.0093`** | `1.0000` | 🟢 Espejo `1-a-1` (`5` de `6` con 1 hija) |
| `QU0316#1` | `UR093` | _(s.p.)_ | `19 / 50` | `18 / 46` | `0.00070` | `0.1302` | `0.0651` | ⚪ Descartado (ceros + `1==1`, no pasa Bonf) |
| `QU0142#1` | `AS130` | Lima | `7 / 12` | `0 / 0` | `0.00130` | `0.2418` | `1.0000` | ⚪ Descartado (valores `1..6`, no pasa Bonf) |
| `QU0276#1` | `UR053E` | _(s.p.)_ | `7 / 35` | `0 / 0` | `0.01060` | `1.0000` | `1.0000` | ⚪ Descartado (no pasa Bonf) |

## Límites e interpretación honesta

- La corrección Bonferroni sobre las `186` fichas elegibles separa con claridad el único verdadero árbol de partición multicolor (`QU0333`, Nazca) de las copias espejo `1-a-1` (`QU0246`, `QU0427`) y del ruido nominal de valores pequeños (`QU0316`, `QU0142`, `QU0276`).
- El acoplamiento `Color–Cuota` (`+1.69` a `+2.28` pts) y los cuartetos `ABAB` (`p = 0.003`) confirman regularidades reales pero **modestas**, coherentes con la gramática cromática de [`H-007`](../H-007-gramatica-imperial-del-color/README.md) y la simetría multiescala de [`H-010`](../H-010-patrones-huanuco-subsidiarias-noknots-y-pares/README.md).

## Cómo reproducir

```bash
python3 analisis/19_m6_topcords_arboles_y_constructivo.py
```

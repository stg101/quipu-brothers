# H-015 — Evidencia física del algoritmo constructivo en `Large`: pre-corte uniforme de cuerdas (`CORD_LENGTH`), grilla métrica no circular (`START_POS`: `S` vs `L/E`) y canutos (`QU0368`)

> **Auditoría de dominio y alcance (Bootcamp, `analisis/23_sensibilidad_fisica_bootcamp.py`):** `okr_termination_dc` define `U` como *unfinished* (sin acabado; explícitamente no roto ni cortado), no «indeterminado». En el script `19`: (1) la rama de **longitudes** sí restringe a `clean_fichas (U1)` y excluye `B` y `U` (**restricción de acabado**); al repetirla admitiendo `U`, el acortamiento se sostiene intacto (**`154/184 = 83.7%`, `−3.89 cm`, `p = 1.37 × 10⁻²¹`**); (2) la rama legada de **grilla de altura `strict_tiers`** (`146/153`, `AUC = 0.9100`, `p = 3.11 × 10⁻³⁵`) **no** restringía a `clean_fichas` (`46/153` quipus eran de fichas no limpias) ni filtraba `TERMINATION` (`1 323` cuerdas rotas `B` incluidas). Al aplicar ambos filtros de forma estricta en `analisis/23`, el efecto físico se mantiene abrumadoramente robusto: **`93/98` (`94.9%`, `mean AUC = 0.9118`, `p = 2.26 × 10⁻²²`)** en `U1` limpias + terminaciones conocidas no-`B` conservando `U`, y **`88/93` (`94.6%`, `mean AUC = 0.9080`, `p = 5.56 × 10⁻²¹`)** excluyendo además `U`. Ver tabla completa en [`datos/sensibilidad_fisica_alcance_y_u.csv`](./datos/sensibilidad_fisica_alcance_y_u.csv).

| Campo | Valor |
| --- | --- |
| **ID** | `H-015` |
| **Estado** | 🟢 Validado (re-validado eliminando prueba circular `100` vs `10`) |
| **Pregunta guía** | Nivel 1 y Nivel 3 |
| **Autor(es)** | David Yrupailla Meza (exploración inicial) · Ricardo Yrupailla Meza (auditoría anti-circularidad y consolidación) |
| **Fecha** | 2026-11-28 |
| **Corpus / edición** | Open Quipu **Large** (`large/quipus.sqlite`: `okr_cord`, `as1_as9_cord`, `okr_knot`, `okr_knot_cluster`, `okr_canuto`; universo limpio `U1 = 373` fichas, sin los 9 artefactos de `H-002`) |
| **Scripts reproducibles** | [`analisis/19_m6_topcords_arboles_y_constructivo.py`](../../../../analisis/19_m6_topcords_arboles_y_constructivo.py) · [`analisis/23_sensibilidad_fisica_bootcamp.py`](../../../../analisis/23_sensibilidad_fisica_bootcamp.py) · [`analisis/test_23_sensibilidad_fisica_bootcamp.py`](../../../../analisis/test_23_sensibilidad_fisica_bootcamp.py) |
| **Uso de IA** | Antigravity / Gemini (Google): formulación de pruebas físicas intra-quipu sobre cuerdas con terminación intacta (`TERMINATION ∉ {'B','U'}`), desglose `no_knots` de borde vs interiores, auditoría de circularidad en `START_POS` (`S` vs `L/E`) e inventario completo de `okr_canuto`. |

> Declarado por componente en la tabla "Declaración de uso de IA" del [README](../../../../README.md) (bases, sección 9).

## Resumen

Usando mediciones físicas en centímetros exclusivas de la edición **`Large`** (invisibles en `Small` y `Medium`) y restringiendo el análisis a **cuerdas con el acabado seleccionado** (`TERMINATION` distinto de rota `'B'` y sin acabado `'U'`, sin los 9 artefactos de `H-002`), encontramos dos regularidades materiales compatibles con hipótesis constructivas y documentamos un caso de empaquetado físico:

1. **Evidencia material de pre-corte uniforme de cuerdas vírgenes y acortamiento físico por anudado (`CORD_LENGTH`):**
   - Si el *khipukamayuq* cortaba y montaba primero un juego de **cuerdas vírgenes de longitud base uniforme** y luego anudaba los valores, el consumo de hilo al hacer nudos acortaría las cuerdas anudadas respecto de las cuerdas intactas que quedaron sin nudos (`no_knots`).
   - En **`150 de 174` quipus íntegros `U1` (`86.2%`, binomial `p = 8.99 × 10⁻²⁴`)**, las cuerdas anudadas intactas son sistemáticamente **más cortas (`−4.07 cm` en promedio)** que las cuerdas intactas `no_knots` del mismo quipu.
   - **Coherencia con [`H-010`](../H-010-patrones-huanuco-subsidiarias-noknots-y-pares/README.md) (borde vs interior):** el acortamiento se verifica por separado tanto frente a `no_knots` de **borde de grupo** (`119 / 150 = 79.3%`, `−3.17 cm`, **`p = 1.17 × 10⁻¹³`**) como frente a `no_knots` **interiores** (`134 / 155 = 86.5%`, `−4.70 cm`, **`p = 1.22 × 10⁻²¹`**). Es decir, **físicamente** nacen como cuerdas vírgenes de la misma plantilla pre-cortada, independientemente de que luego queden sin anudar como separadores de borde (`H-010`) o ranuras vacías interiores (sin requerir imputar `NULL = 0` en pruebas aritméticas).
   - **Dosis–respuesta física:** a mayor número de clústeres de nudos, menor longitud (`r(n_clusters, CORD_LENGTH) < 0` en **`185 / 281 = 65.8%`**, **`p = 6.03 × 10⁻⁸`**), y **incluso fijando cuerdas con exactamente `1` solo clúster**, `r(log10(valor), CORD_LENGTH) < 0` en **`146 / 237 = 61.6%`** (**`p = 2.14 × 10⁻⁴`**).
   - **Control negativo (`p = 0.9860`):** los padres con subsidiarias **no** son más largos que los padres sin subsidiarias (`68 / 163 = 41.7%`).

2. **Grilla métrica horizontal estrictamente NO circular en clúster único (`START_POS`: nudos `S` vs `L/E`):**
   - **Por qué descartamos la prueba `100..900` vs `10..90` en clúster único:** al auditar `okr_knot.TYPE_CODE`, tanto `100..900` (`462 / 480 = 96.3%`) como `10..90` (`2 576 / 2 619 = 98.4%`) están hechos exclusivamente de nudos simples **`S`**. En una cuerda de un único clúster `S`, la altura `START_POS` es precisamente el dato que el catalogador usa para inferir `100` vs `10`, por lo que comparar `START_POS(100..900)` vs `START_POS(10..90)` sería **circular (tautológico)** y queda excluido.
   - **Prueba estrictamente NO circular (`S` decenas `10..90` vs `L`/`E` unidades `1..9`):** aquí la potencia decimal está determinada de manera 100% independiente por la **morfología física del nudo** (`S` = simple para decenas vs `L` = largo / `E` = figura en ocho para unidades). Evaluando únicamente cuerdas con **un solo clúster** de `S` puro (`10..90`) frente a `L`/`E` puro (`1..9`), las decenas se sitúan más cerca del cordón principal en **`146 de 153` quipus (`95.4%`, binomial `p = 3.11 × 10⁻³⁵`)**, con separación métrica **`AUC medio = 0.9100`** (`93` quipus con `AUC >= 0.95`).

3. **Empaquetado físico mediante *canutos* en `okr_canuto` (`QU0368`, Valle de Pisco):**
   - La auditoría completa de `okr_canuto` registra `8` quipus OKR con canutos (`236` canutos en total): `7` `KHIPU_ID` (`212` canutos, de `1` a `6` cuerdas por canuto) sin `quipu_id` mapeado en la tabla curada y **`QU0368`** (`Valle de Pisco`), único quipu curado mapeado, con **`24` canutos tricolores consecutivos** (`8.42 cm` de media) que envuelven **exactamente `4` cuerdas cada uno sin excepción (`24 × 4 = 96` cuerdas)**.

## Evidencia cuantitativa

Tabla completa en [`datos/evidencia_constructiva_revalidada.csv`](./datos/evidencia_constructiva_revalidada.csv).

| Prueba constructiva en `large/quipus.sqlite` (`U1`, sin artefactos `H-002`) | Quipus eval. | Positivos | Tasa | Magnitud del efecto | `p`-valor binomial |
| --- | ---: | ---: | ---: | --- | ---: |
| `CORD_LENGTH(anudadas) < CORD_LENGTH(no_knots)` (global intactas) | 174 | **150** | **86.2%** | **`−4.07 cm`** | **`8.99 × 10⁻²⁴`** |
| `CORD_LENGTH(anudadas) < CORD_LENGTH(no_knots BORDE)` | 150 | **119** | **79.3%** | **`−3.17 cm`** | **`1.17 × 10⁻¹³`** |
| `CORD_LENGTH(anudadas) < CORD_LENGTH(no_knots INTERIOR)` | 155 | **134** | **86.5%** | **`−4.70 cm`** | **`1.22 × 10⁻²¹`** |
| `r(n_clusters, CORD_LENGTH) < 0` intra-quipu | 281 | **185** | **65.8%** | Más clústeres → más corta | **`6.03 × 10⁻⁸`** |
| `r(log10(valor), CORD_LENGTH) < 0` fijando `n_clusters = 1` | 237 | **146** | **61.6%** | Más vueltas → más corta | **`2.14 × 10⁻⁴`** |
| Control negativo: `CORD_LENGTH(con subs) > CORD_LENGTH(sin subs)` | 163 | 68 | 41.7% | Sin pre-alargamiento | `0.9860` |
| **Grilla NO circular (`S` puro `10..90` arriba de `L/E` puro `1..9`, legado script `19`: todas no-artefacto sin filtro `TERMINATION`)** | 153 | **146** | **95.4%** | **`AUC = 0.9100`** (`93` con `≥0.95`) | **`3.11 × 10⁻³⁵`** |
| Empaquetado con canutos (`QU0368` + 7 `KHIPU_ID` sin mapear) | 8 | 1 mapeado | Descriptivo | `QU0368`: `24 × 4 = 96` (`8.42 cm`) | Descriptivo exacto |

### Sensibilidad de alcance y terminación `U` (`analisis/23_sensibilidad_fisica_bootcamp.py`)

Tabla completa en [`datos/sensibilidad_fisica_alcance_y_u.csv`](./datos/sensibilidad_fisica_alcance_y_u.csv) (reproducción legada verificada `34/34` idéntica; `7/7` tests unitarios aprobados).

| Rama / escenario | Universo | Terminación | Quipus eval. | Positivos | Tasa | Efecto principal | `p`-valor binomial |
| --- | --- | --- | ---: | ---: | ---: | --- | ---: |
| Longitud global — legado (`L1`) | `clean_fichas (U1)` | Sin `B` ni `U` (acabado) | 174 | **150** | **86.2%** | **`−4.07 cm`** (med `−3.68`) | **`8.99 × 10⁻²⁴`** |
| Longitud global — admite `U` (`L2`) | `clean_fichas (U1)` | No-`B` con `U` | 184 | **154** | **83.7%** | **`−3.89 cm`** (med `−3.32`) | **`1.37 × 10⁻²¹`** |
| Longitud borde / interior — admite `U` (`L2`) | `clean_fichas (U1)` | No-`B` con `U` | 159 / 165 | **123 / 139** | **77.4% / 84.2%** | **`−2.92 / −4.22 cm`** | **`1.25 × 10⁻¹²` / `3.66 × 10⁻²⁰`** |
| Control neg. subs — admite `U` (`L2`) | `clean_fichas (U1)` | No-`B` con `U` | 172 | 69 | 40.1% | Sin pre-alargamiento | `0.9963` |
| Grilla `S` vs `L/E` — legado (`G1`) | Todas no-artefacto | Sin filtro (`1 323` `B` incl.) | 153 | **146** | **95.4%** | **`AUC = 0.9100`** (`93` `≥0.95`) | **`3.11 × 10⁻³⁵`** |
| Grilla `S` vs `L/E` — solo `U1` (`G2`) | `clean_fichas (U1)` | Sin filtro | 107 | **104** | **97.2%** | **`AUC = 0.9155`** (`65` `≥0.95`) | **`1.26 × 10⁻²⁷`** |
| **Grilla `S` vs `L/E` — `U1` + no-`B` con `U` (`G3`)** | `clean_fichas (U1)` | Conocidas no-`B` con `U` | 98 | **93** | **94.9%** | **`AUC = 0.9118`** (`58` `≥0.95`) | **`2.26 × 10⁻²²`** |
| **Grilla `S` vs `L/E` — `U1` + sin `B` ni `U` (`G4`)** | `clean_fichas (U1)` | Conocidas sin `B` ni `U` | 93 | **88** | **94.6%** | **`AUC = 0.9080`** (`55` `≥0.95`) | **`5.56 × 10⁻²¹`** |

## Límites e interpretación honesta

- **Todas las comparaciones son estrictamente intra-quipu** (cada pieza vota `1` o `0` comparando únicamente sus propias cuerdas dentro del mismo quipu), eliminando cualquier confusión por tamaño del quipu, fibra, colección o museo.
- Excluir explícitamente la comparación circular `100..900` vs `10..90` en clúster único asegura que la evidencia de la grilla métrica repose exclusivamente en morfología física independiente (`S` vs `L/E`).
- **Corrección de alcance en la grilla `strict_tiers`:** el script `19` calculó `146/153` sobre todas las fichas no-artefacto sin filtrar `clean_fichas` ni `TERMINATION` (`46` quipus fuera de `U1` y `1 323` cuerdas rotas `B`). Al corregir ambos filtros en el script `23`, el denominador baja a `98` (`U` admitida) o `93` (`U` excluida), pero la tasa (`94.9%` / `94.6%`) y el `AUC` (`0.9118` / `0.9080`) permanecen prácticamente idénticos (`p <= 5.56 × 10⁻²¹`).

## Cómo reproducir

```bash
python3 analisis/19_m6_topcords_arboles_y_constructivo.py
python3 -m unittest discover -s analisis -p 'test_23_*.py'
python3 analisis/23_sensibilidad_fisica_bootcamp.py
```

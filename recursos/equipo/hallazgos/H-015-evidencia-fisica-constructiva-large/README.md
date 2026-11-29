# H-015 — Evidencia física del algoritmo constructivo en `Large`: pre-corte uniforme de cuerdas (`CORD_LENGTH`), grilla métrica no circular (`START_POS`: `S` vs `L/E`) y canutos (`QU0368`)

| Campo | Valor |
| --- | --- |
| **ID** | `H-015` |
| **Estado** | 🟢 Validado (re-validado eliminando prueba circular `100` vs `10`) |
| **Pregunta guía** | Nivel 1 y Nivel 3 |
| **Autor(es)** | David Yrupailla Meza (exploración inicial) · Ricardo Yrupailla Meza (auditoría anti-circularidad y consolidación) |
| **Fecha** | 2026-11-28 |
| **Corpus / edición** | Open Quipu **Large** (`large/quipus.sqlite`: `okr_cord`, `as1_as9_cord`, `okr_knot`, `okr_knot_cluster`, `okr_canuto`; universo limpio `U1 = 373` fichas, sin los 9 artefactos de `H-002`) |
| **Script reproducible** | [`analisis/19_m6_topcords_arboles_y_constructivo.py`](../../../../analisis/19_m6_topcords_arboles_y_constructivo.py) |
| **Uso de IA** | Antigravity / Gemini (Google): formulación de pruebas físicas intra-quipu sobre cuerdas con terminación intacta (`TERMINATION ∉ {'B','U'}`), desglose `no_knots` de borde vs interiores, auditoría de circularidad en `START_POS` (`S` vs `L/E`) e inventario completo de `okr_canuto`. |

> Declarado por componente en la tabla "Declaración de uso de IA" del [README](../../../../README.md) (bases, sección 9).

## Resumen

Usando mediciones físicas en centímetros exclusivas de la edición **`Large`** (invisibles en `Small` y `Medium`) y restringiendo estrictamente a **cuerdas físicamente intactas** (`TERMINATION` distinto de rota `'B'` e indeterminada `'U'`, sin los 9 artefactos de `H-002`), demostramos dos leyes constructivas materiales y documentamos un caso notable de empaquetado físico:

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
| **Grilla NO circular (`S` puro `10..90` arriba de `L/E` puro `1..9`)** | 153 | **146** | **95.4%** | **`AUC = 0.9100`** (`93` con `≥0.95`) | **`3.11 × 10⁻³⁵`** |
| Empaquetado con canutos (`QU0368` + 7 `KHIPU_ID` sin mapear) | 8 | 1 mapeado | Descriptivo | `QU0368`: `24 × 4 = 96` (`8.42 cm`) | Descriptivo exacto |

## Límites e interpretación honesta

- **Todas las comparaciones son estrictamente intra-quipu** (cada pieza vota `1` o `0` comparando únicamente sus propias cuerdas intactas), eliminando cualquier confusión por tamaño del quipu, fibra, colección o museo.
- Excluir explícitamente la comparación circular `100..900` vs `10..90` en clúster único asegura que la evidencia de la grilla métrica (`AUC = 0.9100`, `p = 3.11 × 10⁻³⁵`) repose exclusivamente en morfología física independiente (`S` vs `L/E`).

## Cómo reproducir

```bash
python3 analisis/19_m6_topcords_arboles_y_constructivo.py
```

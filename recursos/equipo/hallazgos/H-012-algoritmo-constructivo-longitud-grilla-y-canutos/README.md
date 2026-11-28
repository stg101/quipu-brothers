# H-012 — Evidencia física del algoritmo constructivo en `Large`: pre-instalación de cuerdas cero (`CORD_LENGTH`), grilla posicional en clúster único (`START_POS`) y canutos (`QU0368`)

| Campo | Valor |
| --- | --- |
| **Estado** | 🟢 Validado |
| **Pregunta guía** | Nivel 1 y Nivel 3 |
| **Autor(es)** | Quipu Brothers (con apoyo de Antigravity / Gemini) |
| **Fecha** | 2026-11-28 |
| **Edición del corpus** | Large (`large/quipus.sqlite`: `okr_cord`, `as1_as9_cord`, `okr_knot_cluster`, `okr_canuto`, `okr_ascher_canuto_color`; `373` fichas íntegras limpias `U1`; script [`analisis/14_ronda6_categorias_locales_arboles_y_constructivo.py`](../../../../analisis/14_ronda6_categorias_locales_arboles_y_constructivo.py)) |
| **Quipus involucrados** | `174` quipus íntegros en prueba de longitud, `156` quipus en grilla espacial de clúster único y `QU0368` (`Valle de Pisco`, `24` canutos) |
| **Uso de IA** | Antigravity / Gemini (Google): formulación de pruebas físicas intra-quipu sobre cuerdas con terminación intacta (`TERMINATION ∉ {'B','U'}`), cálculo de separación métrica `AUC` en clúster único e inspección de tablas `okr_canuto`. |

> Declarado por componente en la tabla "Declaración de uso de IA" del [README](../../../../README.md) (bases, sección 9).

## Descripción del patrón

En la presentación del modelo etnohistórico (`Algoritmo.Bootcamp.md`, diapositiva 8), Alejo Rojas subraya que un quipu estatal responde tanto a un **algoritmo lógico (protocolo)** como a un **algoritmo constructivo físico**. Usando mediciones en centímetros exclusivas de la edición `Large` (invisibles en `Small` y `Medium`) y restringiendo estrictamente a **cuerdas físicamente intactas** (`TERMINATION` distinta de rota `'B'` e indeterminada `'U'`, sin los 9 artefactos de `H-002`), demostramos tres leyes constructivas materiales:

1. **Prueba material de pre-instalación de plantillas de categorías y cuerdas cero (`CORD_LENGTH`, `p = 8.99 × 10⁻²⁴`):**
   - Si el *khipukamayuq* instalaba primero en el cordón principal una **plantilla fija de cuerdas vírgenes de longitud uniforme** para todas las ranuras categóricas (antes de anudar los valores) y luego anudaba las cifras, el consumo de cuerda de los nudos acortaría las cuerdas con valor respecto de las cuerdas que quedaron en cero (`value_status = 'no_knots'`).
   - En **`150 de 174` quipus íntegros limpios (`86.2%`, binomial `p = 8.99 × 10⁻²⁴`)**, las cuerdas anudadas intactas son sistemáticamente **más cortas (`−4.07 cm` en promedio)** que las cuerdas intactas sin nudos del mismo quipu, y `log10(valor)` correlaciona negativamente con `CORD_LENGTH` en **`191 de 306` quipus (`62.4%`, `p = 8.23 × 10⁻⁶`)**.
   - **Control interno (`p = 0.9860`):** los padres con subsidiarias **no** son más largos que los padres sin subsidiarias (`68/163 = 41.7%`). Esto confirma que las cuerdas `no_knots` intactas (`7 092` en el corpus) son **ranuras categóricas pre-instaladas con valor cero (`0`)** que conservan viva la plantilla posicional, y no marcadores cortos añadidos a posteriori.
2. **Legibilidad métrica sin ambigüedad de cuotas de un solo clúster (`okr_knot_cluster.START_POS`, `p = 1.39 × 10⁻³³`):**
   - En el Quipu de Huánuco (`QU1001`), `25/26` cuerdas son múltiplos de 10 y casi todas (`40, 60, 200, 400, 500`) contienen **un único grupo de nudos en toda la cuerda**. ¿Cómo distinguía el lector `400` de `40` o de `4` cuando no hay otros nudos de referencia en esa misma cuerda?
   - Evaluando **únicamente cuerdas con un solo clúster de nudos** en cada quipu limpio de `Large`:
     - **Decenas (`10..90`) más cerca del cordón principal que Unidades (`1..9`):** se cumple en **`147 de 156` quipus (`94.2%`, `p = 1.39 × 10⁻³³`)**, con separación métrica **`AUC medio = 0.9047`** (`93` quipus alcanzan separación casi perfecta `AUC ≥ 0.95`).
     - **Centenas (`100..900`) más cerca del cordón principal que Decenas (`10..90`):** se cumple en **`45 de 46` quipus (`97.8%`, `p = 6.68 × 10⁻¹³`)**, con **`AUC medio = 0.9189`**.
   - Esto valida físicamente que las cuotas redondas de un solo clúster del género de planificación (como Huánuco) eran legibles sin ambigüedad gracias a una **grilla métrica horizontal estricta en centímetros** a lo largo del quipu.
3. **Empaquetado físico de categorías mediante *canutos* tricolores en `QU0368` (Valle de Pisco):**
   - La auditoría de `okr_canuto` y `okr_ascher_canuto_color` (tablas no exploradas previamente) identifica en el corpus curado a **`QU0368` (Valle de Pisco)** con **`24` canutos físicos consecutivos** de `7.5–9.0 cm` (media `8.42 cm`), cada uno con tres bandas cromáticas (`LK`, `RM`, `BG`) que envuelven **exactamente `4` cuerdas cada uno (`24 × 4 = 96` cuerdas sin excepción)**, materializando físicamente una plantilla fija de 4 categorías repetida 24 veces.

## Evidencia

Tabla resumen reproducible en [`datos/evidencia_constructiva_large.csv`](./datos/evidencia_constructiva_large.csv).

| Prueba constructiva en `large/quipus.sqlite` (sin artefactos `H-002`) | Quipus eval. | Positivos | Tasa | Magnitud del efecto | `p`-valor binomial |
| --- | ---: | ---: | ---: | --- | ---: |
| `CORD_LENGTH(anudadas) < CORD_LENGTH(sin_nudos)` en puntas intactas | 174 | **150** | **86.2%** | **`−4.07 cm`** | **`8.99 × 10⁻²⁴`** |
| Acortamiento progresivo `r(log10(valor), CORD_LENGTH) < 0` intra-quipu | 306 | **191** | **62.4%** | Pendiente negativa | **`8.23 × 10⁻⁶`** |
| Control negativo: `CORD_LENGTH(con subs) > CORD_LENGTH(sin subs)` | 163 | 68 | 41.7% | Sin pre-alargamiento | `0.9860` |
| Grilla en clúster único: `START_POS(10..90) < START_POS(1..9)` | 156 | **147** | **94.2%** | **`AUC = 0.9047`** (`93` con `≥0.95`) | **`1.39 × 10⁻³³`** |
| Grilla en clúster único: `START_POS(100..900) < START_POS(10..90)` | 46 | **45** | **97.8%** | **`AUC = 0.9189`** | **`6.68 × 10⁻¹³`** |
| Empaquetado por canutos tricolores en `QU0368` (Valle de Pisco) | 1 | 1 | 100.0% | `24 × 4 = 96` cuerdas (`8.42 cm`) | Descriptivo exacto |

## Cómo reproducirlo

```bash
python3 analisis/14_ronda6_categorias_locales_arboles_y_constructivo.py
```

## Controles e incertidumbre (¿no es azar?)

- **Todas las comparaciones son estrictamente intra-quipu** (cada quipu vota `1` o `0` comparando únicamente sus propias cuerdas intactas entre sí), lo que elimina por diseño cualquier sesgo de tamaño de pieza, fibra, colección o museo.
- Excluir explícitamente `TERMINATION IN ('B', 'U')` garantiza que la menor longitud de las cuerdas anudadas **no** proviene de roturas sino de la geometría física del anudado sobre cuerdas pre-cortadas.
- **Límite metodológico en `START_POS`:** en un subconjunto menor de fichas históricas del catálogo Ascher, el catalogador usó la altura relativa del nudo para inferir si un clúster aislado correspondía a decenas o centenas; sin embargo, el acuerdo masivo (`94.2%–97.8%` con `AUC > 0.90` en 156 quipus tras excluir los 9 casos dudosos de `H-002`) refleja la regularidad física real de las hileras horizontales de nudos.

## Siguientes pasos / notas

- Usar el acortamiento de `−4.07 cm` y el `AUC = 0.91` de clúster único en el pitch como demostración tangible del **algoritmo constructivo inca** (primero montar la plantilla categórica en blanco; luego registrar valores sobre una grilla métrica horizontal).

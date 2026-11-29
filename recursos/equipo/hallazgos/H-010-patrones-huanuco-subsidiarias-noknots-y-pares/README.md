# H-010: Pruebas formales sobre las hipótesis del modelo de Huánuco (`presentacion-resumen.md`): simetría multiescala, separadores `no_knots`, pares numéricos y descartes nulos

| Campo | Valor |
| --- | --- |
| **ID** | `H-010` |
| **Estado** | 🟢 Validado (positivos globales + descartes honestos) |
| **Pregunta guía** | Nivel 3 (regularidad verificable vs coincidencia) y Nivel 1 |
| **Autor** | Ricardo Yrupailla Meza |
| **Fecha** | 2026-11-28 |
| **Corpus / edición** | Open Quipu **Medium + Large** (`331` fichas limpias en 14; `357` en 15; sin los 9 artefactos de `H-002`; `NULL != 0`; referencia `QU1001` y `recursos/oficiales/presentacion-resumen.md`) |
| **Scripts reproducibles** | [`analisis/14_patrones_modelo_huanuco_nulos.py`](../../../../analisis/14_patrones_modelo_huanuco_nulos.py) · [`analisis/15_subsidiarias_topcords_noknots_pares.py`](../../../../analisis/15_subsidiarias_topcords_noknots_pares.py) |

## Resumen

Sometimos a pruebas permutacionales estrictas (`1 999` permutaciones + FWER de ronda completa + nulo de máscara fija en `14`; `500` permutaciones intra-quipu en `15`) las hipótesis matemáticas, cromáticas y estructurales derivadas directamente de [`presentacion-resumen.md`](../../../oficiales/presentacion-resumen.md) y `QU1001`.

### Regularidades verificadas (sobreviven controles nulos estrictos)
1. **División simétrica heterogénea global (script `14`):** **`55 / 309` fichas** presentan pares adyacentes intra-grupo iguales en `>= 2` escalas numéricas distintas (`>= 10`), frente a `29.60` esperadas preservando exactamente el multiconjunto de valores y los huecos `NULL` (`p = 0.0005`, **`p_R6A = 0.0060`** tras corrección de 6 familias × 2 ramas). El ordenamiento monótono de grupos también sobrevive ambos nulos (`p_R6A = 0.036`). En nuestro Top 5, `QU0184` tiene `5` pares a `5` escalas (`1000, 620, 500, 200, 10`, `p_ind = 0.0010`) y `QU0552` `5` pares a `4` escalas (`40, 266, 667, 500`, `p_ind = 0.0045`), aunque ninguna ficha individual supera FWER completa de toda la ronda.
2. **Cuerdas intactas sin nudos (`no_knots`) como separadores estructurales (script `15`):** sobre `252` fichas elegibles (`8 592` cuerdas `no_knots` intactas), el **`43.8%`** se concentra en **bordes de grupo** frente al `36.3%` esperado al azar (`2 881` obs vs `2 591` nulo, **`p = 0.002`**). Esto confirma empíricamente que las `no_knots` cumplen un rol delimitador en fronteras de grupo (razón por la cual mantenemos `NULL != 0` en los tests aritméticos; ver complemento físico de pre-corte en [`H-015`](../H-015-evidencia-fisica-constructiva-large/README.md)).
3. **Jerarquía de magnitud `L1 → L2` (script `15`):** sobre `6 074` pares padre `L1` → hijo `L2`, las subsidiarias miden una mediana de **`0.250×`** el valor del padre (`4 538` menores vs `1 114` mayores, sign-test `p ≈ 0`).
4. **Top Cords (`T`) como cuerdas-suma adyacentes de Locke (script `15`, corregido tras auditoría):** en Open Quipu las `Top Cords` (`okr_classification = 'T'` o `okr_level < 0`, `377` cuerdas en `43` quipus) nunca comparten el `okr_group_id` del grupo que resumen, sino que llevan su propio grupo unitario inmediatamente adyacente (`recorded_order = min_ord − 1` o `max_ord + 1`). Al corregir el emparejamiento por adyacencia física (y abarcar las `116` Top Cords con `okr_level = 1, okr_classification = 'T'`), **`20` quipus** presentan sumación exacta `T == ∑ grupo adyacente` (`56` Top Cords en todo el corpus; prueba nula estricta en universo limpio `U1` y vínculo con `M = 6` en [`H-013`](../H-013-plantilla-m6-y-top-cords-adyacentes/README.md)), lo cual además unifica las cuerdas-resumen `len(G) = 1` detectadas en [`H-008`](../H-008-reconciliacion-contable-y-partida-doble/README.md) (`QU0343`, `QU0389`, `QU0007`, `QU0006`).
5. **Autopsia de pares duplicados — copian NÚMEROS, no colores (script `15`):** en los pares verificados de `H-006` (`QU0290↔QU0291` `16/16` exactos, `QU0048↔QU0346` `32` exactos `>= 100`, `QU0094↔QU0571` `34` exactos `>= 100` con deltas sistemáticos `±10` de auditoría), el acuerdo de color base entre copias es apenas **`0–31%`** y en **ningún par** se invierte `R/V` o `S/Z`. Esto corrobora empíricamente el punto 4.1 de `presentacion-resumen.md`: el color específico no altera la lectura numérica. *(Matiz honesto: `QU0223` no se corrobora en valores `>= 100`.)*

### Narrativas del modelo / literatura descartadas honestamente al escala de corpus
- **Ratios fijos adyacentes `2:1`, `5:1`, `10:1` (script `14`):** `161` pares núcleo observados vs `145.7` esperados (`p = 0.086`; extendido `244` vs `229.2`, `p = 0.157`; **`0`** fichas pasan FWER de familia).
- **Orden puro de las 6 categorías locales y forma en "U" apertura–cierre (script `14`):** sin exceso robusto tras fijar la máscara de completitud (`p_R6A = 0.144` en `rho >= 0.85` y `p = 0.687` en forma en "U"); la economía cromática mínima (`<= 2` colores dominantes en `39.7%` del corpus) tampoco predice cuotas `m10` (`p = 0.352`).
- **"Efecto `68` azul" / subsidiarias de ajuste menos redondas (script `15`):** los hijos `L2` son **más** múltiplos de 10 que sus padres (`34.6%` vs `21.1%`), `OR(no-redondo | color distinto) = 0.95 ≈ 1`, y en los 18 quipus mayoritariamente redondos las cuerdas no-`m10` no se concentran en colores raros (`15.7%`) ni al final (`23.6%`).

## Evidencia cuantitativa

Resumen completo en [`datos/resumen_ronda6_huanuco_noknots_pares.csv`](./datos/resumen_ronda6_huanuco_noknots_pares.csv).

## Límites e interpretación honesta

- Que `55/309` fichas exhiban adyacencias simétricas multiescala indica un fenómeno real de agrupación/duplicación de partidas a nivel de corpus, pero no identifica por sí solo una firma única de tributación tipo Huánuco.
- Los descartes honestos demuestran que los detalles narrativos específicos de la reconstrucción colonial de `QU1001` (ratios exactos `120:60`/`400:40`, el `68` azul, o los 6 oficios puros sin covariables) no deben forzarse sobre el corpus arqueológico.

## Cómo reproducir

```bash
python3 analisis/14_patrones_modelo_huanuco_nulos.py
python3 analisis/15_subsidiarias_topcords_noknots_pares.py
```

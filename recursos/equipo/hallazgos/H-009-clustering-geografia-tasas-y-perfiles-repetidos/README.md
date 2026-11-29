# H-009: Clustering no supervisado, geografía (controlando efecto museo), tasas exactas, perfiles proporcionales repetidos y continuidad entre grupos

| Campo | Valor |
| --- | --- |
| **ID** | `H-009` |
| **Estado** | 🟢 Validado (con límites explícitos) |
| **Pregunta guía** | Nivel 1 y Nivel 3 (patrones corpus-wide independientes del molde Huánuco y control de sesgos) |
| **Autor** | Ricardo Yrupailla Meza |
| **Fecha** | 2026-11-28 |
| **Corpus / edición** | Open Quipu **Medium + Large** (`331` fichas íntegras limpias en clustering/geografía/proporciones; `358` en autocorrelación de grupos; sin los 9 artefactos de `H-002`; `NULL != 0`) |
| **Scripts reproducibles** | [`analisis/09_clustering_geografia_y_tasas.py`](../../../../analisis/09_clustering_geografia_y_tasas.py) · [`analisis/10_contabilidad_restas_balances_periodos.py`](../../../../analisis/10_contabilidad_restas_balances_periodos.py) |

## Resumen

Para explorar qué agrupaciones y regularidades emergen del corpus **sin forzar el molde de Huánuco (`QU1001`)**, ejecutamos cuatro pruebas independientes con controles estrictos de multiplicidad (Holm, Benjamini-Hochberg y FWER sobre hasta `9 999` permutaciones):

1. **Clustering no supervisado (`331` fichas limpias, 21 rasgos):** la mejor partición completa (`Ward K = 6`) es **débil** (`Silhouette = 0.0890`, estabilidad `ARI = 0.390`, control nulo de selección `p = 0.330` en 199 permutaciones). Además, su clúster `C6` (`82` fichas, de las cuales `53` son serie `AS`) captura un **efecto de catalogador/ausencia de metadatos (`R/V`, `S/Z`)**, confirmando el sesgo de colección reportado en la literatura ML sobre Open Quipu. Sin las 4 columnas de registro constructivo se obtiene `Ward K = 4` (`Silhouette = 0.1184`, `ARI = 0.570`). Conclusión honesta: **no existen "familias naturales discretas" por clustering ciego**, lo que refuerza el valor de nuestra taxonomía explícita por reglas verificables (`H-002`).
2. **Geografía con control de catalogador y museo (`1 999` permutaciones, PERMANOVA euclídea):** la asociación multivariada entre sitio y estructura **sobrevive** en todos los rasgos (`F = 3.47`, `R² = 0.143`, `p_Holm = 0.0045`), en rasgos invariantes (`F = 3.42`, `R² = 0.141`, `p_Holm = 0.0045`), restringiendo a serie `UR` (`F = 3.35`, `R² = 0.170`, `p_Holm = 0.0045`) e **incluso permutando estrictamente dentro del mismo museo en `UR` (`p_Holm = 0.0155`, `61` objetos intercambiables)**. Sin embargo, el cruce clúster-sitio no sobrevive (`ARI = 0.0353`, `p = 0.6525`) y ninguna firma individual `sitio × rasgo` supera BH/Holm: existe variación geográfica residual real en el corpus, pero **no escuelas regionales discretas separadas de museo/campaña**.
3. **Tasas porcentuales exactas vs perfiles proporcionales repetidos (`9 999` permutaciones, FWER conjunta):**
   - En porcentajes canónicos (`1%`..`50%`), solo **`3` fichas** pasan FWER conjunta (`0.0192`) en igualdad **exacta**: **`QU0552`** (`G4`: `4 × 40 / 160 = 25%`), **`QU0269`** (`10 × 10 / 100 = 10%`) y **`QU0153`** (`15/20` cuerdas `= 22 / 440 = 5%`) — regularidades de cuotas iguales, no prueba de tasas tributarias tipo Huánuco.
   - En cambio, la señal más potente corpus-wide es la **repetición posicional de perfiles proporcionales entre grupos internos**: **`42 / 119` fichas evaluables (35.3%)** superan FWER conjunta (`<= 0.05`; Top 10 con **`FWER = 0.0062`**), manteniendo fija la suma y el multiconjunto de cada grupo. Destacan `QU0499` (`coherencia = 0.99997`, 9 triples donde `7/9` cumplen `primero = suma del resto`), `QU0571` (`0.99957`, 3 grupos de 11), `QU0131` (`0.99792`, 4 grupos de 8), `QU0161` (`0.99462`, 11 grupos de 4) y `QU0476` (`0.98631`, 8/8 triples `a = b + c`).
4. **Continuidad secuencial entre grupos (`lag-1`) vs hipótesis calendárica (`500` permutaciones):** **`37` fichas** muestran autocorrelación `lag-1` significativa entre sumas de grupos consecutivos (`p <= 0.05`, `r > 0.3`, e.g., `QU0007` `r = 0.67`, `QU0148` `r = 0.67`, `QU0240` `r = 0.66`, todos `p = 0.002`), consistente con series ordenadas (temporales, espaciales o jerárquicas). En cambio, entre los **`24` quipus** con exactamente `12` o `24` grupos, **ninguno suma `~365` ni `~730`**, por lo que la hipótesis de calendario día-a-día queda **no confirmada**.

## Evidencia cuantitativa

### 1. PERMANOVA geográfica y control de sesgo de colección (`1 999` permutaciones, Holm sobre 9 contrastes)

| Contraste | `N` | Sitios / grupos | `pseudo-F` | `R²` | `p` crudo | `p_Holm (9)` | `N` intercambiable | Lectura |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `all_features` (sitios `>=6`) | 176 | 9 | 3.4729 | 0.1426 | 0.0005 | **0.0045** | 176 | Asociación global (mezcla sitio + registro) |
| `invariant_features` | 176 | 9 | 3.4209 | 0.1408 | 0.0005 | **0.0045** | 176 | Sobrevive sin `R/V`, `S/Z` ni indicadores de ausencia |
| `UR_only_invariant` | 140 | 9 | 3.3459 | 0.1697 | 0.0005 | **0.0045** | 140 | Sobrevive fijando serie `UR` |
| **`UR_only_within_museum`** | 140 | 9 | 3.3459 | 0.1697 | **0.0155** | **0.0155** | **61** | **Sobrevive permutando estrictamente dentro del mismo museo** |
| `effect_catalog_all` | 328 | 3 | 10.3247 | 0.0597 | 0.0005 | **0.0045** | 328 | Sesgo real de catálogo en rasgos completos |
| `effect_catalog_invariant` | 328 | 3 | 2.4374 | 0.0148 | 0.0005 | **0.0045** | 328 | Baja `4.2×` al quitar columnas constructivas, pero no desaparece |
| `effect_museum_all` | 248 | 16 | 3.5129 | 0.1851 | 0.0005 | **0.0045** | 248 | Fuerte efecto museo en rasgos completos |
| `effect_museum_invariant` | 248 | 16 | 2.6172 | 0.1447 | 0.0005 | **0.0045** | 248 | Efecto museo residual (muchos sitios pertenecen a 1 solo museo) |

### 2. Tasas exactas (`3` fichas) y Top perfiles proporcionales repetidos (`42/119` fichas, `9 999` perms)

| Familia | Quipu | Estructura evaluada | Métrica | `p` individual | `FWER` conjunta | Lectura honesta |
| --- | --- | --- | --- | ---: | ---: | --- |
| Tasas exactas | **`QU0552`** | Bloque `#9–#12` (`4 × 40`, total `160`) | `4/4` a `25.0%` exacto | `0.00010` | **0.0192** | Cuotas uniformes exactas (coincide con G4 de `H-003`) |
| Tasas exactas | **`QU0269`** | Bloque `#9–#18` (`10 × 10`, total `100`) | `10/10` a `10.0%` exacto | `0.00020` | **0.0192** | Cuotas uniformes exactas |
| Tasas exactas | **`QU0153`** | L1 completo (`15/20` cuerdas `= 22`, total `440`) | `15/20` a `5.0%` exacto | `0.00010` | **0.0192** | Reparto homogéneo de 22 sobre total 440 |
| Perfiles repetidos | **`QU0499`** | `9` grupos de `3` (`[0.500, 0.013, 0.487]`) | Coherencia `0.99997` | `0.00010` | **0.0062** | `7/9` triples cumplen `a = b + c` (Incahuasi `d=47`, ver `H-006`) |
| Perfiles repetidos | **`QU0571`** | `3` grupos de `11` | Coherencia `0.99957` | `0.00010` | **0.0062** | Plantilla posicional de 11 columnas (par de `QU0094`, `H-006`) |
| Perfiles repetidos | **`QU0131`** | `4` grupos de `8` | Coherencia `0.99792` | `0.00010` | **0.0062** | Libro mayor tabular `AS120` (ver `H-008`) |
| Perfiles repetidos | **`QU0161`** | `11` grupos de `4` | Coherencia `0.99462` | `0.00010` | **0.0062** | Esquema proporcional repetido en 11 bloques |
| Perfiles repetidos | **`QU0476`** | `8` grupos de `3` (`[0.500, 0.431, 0.069]`) | Coherencia `0.98631` | `0.00010` | **0.0062** | `8/8` triples `a = b + c` (Incahuasi `d=15`, ver `H-006`) |

### 3. Autocorrelación `lag-1` entre grupos consecutivos (`37` fichas con `p <= 0.05`, `r > 0.3`)

Ejemplos líderes (`p = 0.002` en 500 permutaciones de orden de grupos): **`QU0007`** (`37` grupos, `r = 0.67`), **`QU0148`** (`21` grupos, `r = 0.67`), **`QU0240`** (`24` grupos, `r = 0.66`, Leymebamba), **`QU0421`** (`40` grupos, `r = 0.64`), **`QU0089`** (`17` grupos, `r = 0.62`), **`QU0187`** (`45` grupos, `r = 0.60`, par de `QU0455` en `H-006`), **`QU0413`** (`22` grupos, `r = 0.57`), **`QU0160`** (`10` grupos, `r = 0.56`), **`QU0161`** (`25` grupos, `r = 0.54`) y **`QU0239`** (`30` grupos, `r = 0.50`).

Resumen estructurado en [`datos/resumen_clustering_geografia_perfiles.csv`](./datos/resumen_clustering_geografia_perfiles.csv).

## Límites e interpretación honesta

- **Sin clases naturales por clustering ciego:** `Ward K = 6` tiene `Silhouette = 0.089` y `p = 0.33` bajo control de selección; proyectar `QU1001` por centroide al espacio completo lo manda a `C6` precisamente por la ausencia de `R/V` y `S/Z` en la reconstrucción etnohistórica, no por parentesco arqueológico.
- **Geografía ≠ escuelas separadas:** sitios clave como Leymebamba, Incahuasi y Armatambo residen cada uno en un único museo o campaña, por lo que no son intercambiables dentro de museo; el `p_Holm = 0.0155` intra-museo se apoya en `61` objetos intercambiables y prueba asociación residual global, no firmas regionales aisladas.
- **Cuotas uniformes ≠ impuesto porcentual:** que cuatro cuerdas valgan `40` (`25%` de `160` en `QU0552`) o diez valgan `10` (`10%` de `100` en `QU0269`) refleja reparto igualitario; en cambio, las 42 fichas con perfiles proporcionales repetidos muestran **plantillas contables posicionales** estables que abarcan varios géneros taxonómicos (`14` protocolos multibloque, `14` seriados cromáticos, `9` sumación, `4` tally, `1` fragmentaria).
- **Autocorrelación ≠ calendario:** la continuidad `lag-1` entre grupos es compatible con series temporales, listas espaciales o jerarquías ordenadas, pero los 24 quipus de `12`/`24` grupos no suman `~365`/`~730` días.

## Cómo reproducir

```bash
python3 analisis/09_clustering_geografia_y_tasas.py
python3 analisis/10_contabilidad_restas_balances_periodos.py
```

## Exploración complementaria 36/37

Se ejecutaron [clusters, vecinos y analogías por categorías](../../notas/clusters-y-similares-ejecutados.md) con vectores parciales y cobertura explícita. Sus resultados descriptivos complementan este hallazgo; no sustituyen sus pruebas ni heredan sus p-valores. Las nuevas vecindades no son un Top 5 validado ni identificaciones de oficios.

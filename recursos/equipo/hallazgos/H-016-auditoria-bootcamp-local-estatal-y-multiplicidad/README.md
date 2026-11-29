# H-016 — Auditoría del modelo Huánuco (`Algoritmo Detalle.md`): referencia, categorías locales por separado, arquitectura estatal, jerarquía espacial y multiplicidad conjunta (154 contrastes)

| Campo | Valor |
| --- | --- |
| **ID** | `H-016` |
| **Estado** | 🟢 Validado (auditoría exploratoria con controles nulos y Holm conjunto sobre 154 contrastes) |
| **Pregunta guía** | Nivel 3 (regularidad verificable vs coincidencia) y Nivel 1 (patrones estructurales y numéricos compatibles con el modelo) |
| **Autor(es)** | Equipo Quipu Brothers (auditoría metodológica y estadística) |
| **Fecha** | 2026-11-28 |
| **Edición del corpus** | Open Quipu **Medium + Large** (`331` fichas limpias conservadoras; `149` protocolos multibloque; sin los 9 artefactos de `H-002`; `NULL != 0`; `U = unfinished` conservado en corrida principal según `okr_termination_dc`; referencia [`Algoritmo Detalle.md`](../../../oficiales/Algoritmo.Bootcamp/Algoritmo%20Detalle.md) y `modelo-huanuco`) |
| **Quipus involucrados** | Universo agregado `N = 331` limpias (`149` protocolos multibloque); ejemplos descriptivos de `14` en `rho >= 0.95`: `QU0109`, `QU0168`, `QU0310`, `QU0343`, `QU0465`, `QU0521` (ninguno individualmente significativo tras FWER de ronda completa) |
| **Uso de IA** | Codex (OpenAI; subagentes coordinados) y Antigravity / Gemini (Google; subagentes coordinados): auditoría de referencia (`22`), corrección del vector del script `14`, protocolos y pruebas de categorías locales (`20`), arquitectura estatal/espacial (`21`), multiplicidad conjunta (`24`), sensibilidad física (`23`) y cruces de color dual, región y convergencia (`25`), documentado en la tabla del [README](../../../../README.md). |

> Si usaste IA para encontrar o analizar este patrón, decláralo arriba **y** agrega la fila correspondiente en la tabla "Declaración de uso de IA" del [README](../../../../README.md) (bases, sección 9).

## Descripción del patrón

Al contrastar sistemáticamente nuestro pipeline previo frente a la exposición completa del modelo etnohistórico ([`recursos/oficiales/Algoritmo.Bootcamp/Algoritmo Detalle.md`](../../../oficiales/Algoritmo.Bootcamp/Algoritmo%20Detalle.md)), identificamos **tres tipos distintos de hallazgos**:

1. **Un error real de referencia en el script `14` (corregido y reejecutado):** el script `14` evaluaba el perfil ordinal local con el vector erróneo `[360, 440, 240, 120, 60, 160]` (rangos `#7-10 / #11-12 / #13 / #14-16 / #17 / #18-21`, Spearman `0.9429` contra el perfil canónico), lo que había llevado a descartar el orden local (`p_R6A = 0.144`). Al corregir **únicamente** la referencia al vector canónico `H6 = [360, 440, 240, 180, 40, 120]` (`#7-10 / #11-12 / #13 / #14-17 / #18 / #19-21`) con la misma semilla, `B = 1999`, universo, nulos y correcciones, emerge un **exceso agregado robusto** (`27` a `rho >= 0.85` y `6` a `rho >= 0.95`, `p_R6A = 0.036` en ambos nulos), mientras las demás familias del script `14` permanecen idénticas bit a bit (ver [`H-010`](../H-010-patrones-huanuco-subsidiarias-noknots-y-pares/README.md)).
2. **Auditoría aritmética y de dominio (`analisis/22`):** las distintas representaciones del modelo no suman lo mismo (**`3 880`** suma literal de los 23 servicios = `1 500 + 1 380 + 1 000`; **`4 000`** total ideal de planificación —brecha de `120` que **no se imputa**—; **`4 028`** suma de las 26 `L1` del CSV = `3 880 + 148`; **`30`** en dos subsidiarias del CSV que no deben sumarse automáticamente como censo). Además, `model_group_spacing.csv` tiene `0/7` grupos con espaciado físico medido (`illustrative` / `not_applicable`) y, en el diccionario oficial `okr_termination_dc`, **`U` significa *unfinished* (*not knotted; not broken; not cut... just ends*)**, no *unknown* ni *broken*.
3. **Pruebas dedicadas por categoría local (`analisis/20`) y arquitectura estatal/espacial (`analisis/21`) con escalado libre y tolerancias predefinidas (`0/5/10/20%`), consolidadas con Holm conjunto sobre los 154 contrastes (`analisis/24`):**
   - **Relaciones locales compatibles a nivel agregado:** triples iguales aproximados (análogo morfológico de *artesanos* `40-40-40`, tanto en agrupación como en orden intragrupo) y secuencia de tres valores iguales seguidos de uno mayor (análogo de *productores* `40-40-40-60` y vector `[1, 1, 1, 1.5]` al `20%`).
   - **Relaciones estatales/terminales compatibles a nivel agregado:** tres pares contiguos aproximadamente iguales de magnitudes distintas (análogo numérico de `400/400, 150/150, 200/200` al `20%`) y pareja terminal aproximadamente igual en cualquiera de los extremos (análogo bidireccional de `500/500` al `5/10/20%`).
   - **Sin exceso observado:** extractores (`[2, 1, 2, 1]` y razón libre repetida), tejedores (`10:1` y pareja dominante `>= 2`), y proxies de subsidiaria `1:6` / hija pequeña (`<= 0.3`).
   - **No contrastables o no concluyentes:** *cazadores* (`40` aislado) y *pastores* (`240` aislado; el CSV oficial no registra hija en `#13`) no tienen firma numérica escala-invariante; la jerarquía física por mayores huecos reales (`START_POSITION - END_POSITION`) cuenta con apenas **`15/331`** fichas con mayor hueco único y **`7/331`** con dos huecos mayores únicos (`7` y `5` en protocolos), resultando **no concluyente por baja cobertura métrica**, no refutada.

> **Separación epistémica estricta:** semejanza morfológica, regularidad estadística agregada e identificación de ocupaciones/roles históricos son afirmaciones distintas. Ningún contraste de esta auditoría identifica extractores, tejedores, artesanos, tributo estatal ni reserva militar en piezas individuales.

## Evidencia

### 1. Matriz de cobertura (`Algoritmo Detalle.md` → hipótesis → prueba → resultado → límite)

Tabla completa en [`datos/matriz_cobertura_bootcamp.csv`](./datos/matriz_cobertura_bootcamp.csv).

La [revisión integral posterior](../../notas/cobertura-integral-del-modelo.md) conserva esta auditoría y distingue lo probado de las combinaciones aún pendientes. Spearman sobre seis sumas compara el orden de sus tamaños; no identifica las seis ocupaciones ni demuestra su orden semántico. Cambiar cantidades de ejecución puede alterar ese orden de tamaños sin cambiar el orden de categorías propuesto por la referencia.

| Tramo / concepto en `Algoritmo Detalle.md` | Prueba formal | Resultado principal | Veredicto |
| --- | --- | --- | --- |
| Sumas `4 000` / `3 880` / `4 028` y espaciado ilustrativo | `analisis/22` | `3 880` literal (brecha `120` sin imputar); `4 028` en 26 `L1` del CSV; `0/7` huecos medidos | Auditado sin imputar |
| Perfil ordinal de seis magnitudes (`H6 = [360, 440, 240, 180, 40, 120]`); no categorías identificadas | `analisis/14` (corregido) | `27` a `rho >= 0.85` (vs `8.39` máscara) y `6` a `rho >= 0.95` (vs `1.00`), **`p_R6A = 0.036`** en ambos | Compatible agregado (corrige `p = 0.144`) |
| Artesanos (`40-40-40`, triple aprox. igual) | `analisis/20` + `24` | Agrupación exacto: `34/296` vs `12.53` (`22/142` vs `6.30` prot.); orden intragrupo exacto: `34` vs `23.85` (**`Holm-154 = 0.0308`**) | Compatible agregado |
| Productores (`40-40-40-60`, trío igual + mayor y `[1,1,1,1.5]`) | `analisis/20` + `24` | Trío+mayor agrupación: `32/273` vs `17.49` (10%), `50` vs `30.88` (20%), prot. exacto `12/138` vs `3.99`; `[1,1,1,1.5]` solo 20% `23/273` vs `10.93` (**`Holm-154 = 0.0308`**) | Compatible agregado (mostrar todas las tol.) |
| Extractores (`[2,1,2,1]` y razón libre repetida) | `analisis/20` + `24` | `[2,1,2,1]` exacto `0/273`; tol. 20% `8` vs `5.44` (`p = 0.160`); razón repetida 10% `34` vs `32.91` (`p = 0.444`) | Sin exceso observado |
| Tejedores (`10:1` y dominante `>= 2`) | `analisis/20` + `24` | `10:1` exacto `10/320` vs `11.61` (`p = 0.772`); 10% `62` vs `69.58` (`p = 0.953`) | Sin exceso observado |
| Pastores (`240` + proxy `1:6`) y Cazadores (`40`) | `analisis/20` + `22` | Proxy `1:6` exacto `20/187` vs `22.20` (`p = 0.808`); singletons no contrastables a escala libre | No identificable / sin exceso proxy |
| Bloque estatal (3 pares de magnitudes distintas) | `analisis/21` + `24` | Tol. 20% agrupación ficha (`B=4999`): `17/284` vs `5.79` y prot. `13/143` vs `3.33` (**`Holm-154 = 0.0308`**); tol. `0/5/10%` y orden intragrupo sin exceso Holm | Compatible agregado (tol. 20%) |
| Cierre / síntesis terminal (`500/500`, inicio o final) | `analisis/21` + `24` | Agrupación ficha (`B=4999`): todas 10% `32/235` vs `18.07` y 20% `43/235` vs `27.49`; prot. 5% `17/122` vs `7.28` y 10% `24/122` vs `11.09` (**`Holm-154 = 0.0308`**). Todas 5%: `p = 0.0010` (`Holm-44 = 0.038`, `Holm-154 = 0.127`) | Compatible agregado (bidireccional) |
| Jerarquía espacial (1 y 2 mayores huecos reales) | `analisis/21` + `24` | Solo `15` fichas con mayor hueco único y `7` con 2 mayores huecos únicos (`7` y `5` en prot.); `p = 0.126–0.848` | No concluyente (baja cobertura) |
| Complementariedad dual cromática (`:` / `-` en pares iguales) | `analisis/25` | `0/9` contrastes con enriquecimiento (`Holm = 1.0`); en parejas terminales hay **agotamiento** de `:/-` (`10.94%` vs `23.65%`, `Holm_bilat = 0.0252`, `OR = 0.342`) | No confirmado (opuesto en terminales) |
| Adaptación regional Sierra vs. Costa / Lima–Ica (§5) | `analisis/25` | `0/14` contrastes significativos (`Holm >= 0.449`); reserva terminal sí aparece en Lima/Ica (`24/140 = 17.1%` tol. 10%) y `17/17` casos de 3 pares estatales están en Lima/Ica *(Sierra limpia: solo `N=19`, `5` evaluables en extremos, 100% Leymebamba)* | No confirmado (baja cobertura serrana) |
| Convergencia de 5 motivos Bootcamp y cruce con Top 5 `H-003` | `analisis/25` | Holm **conjunto de 12 colas** (2 cohortes × 2 variantes): en `N=331`, `>=2` `41` vs `24.92` (`0.0024`), `>=3` `10` vs `3.79` (`0.0070`); `>=4` `2` vs `0.34` **no significativo** (`0.164`, antes `0.041` por bloque). En `149` prot. solo `>=2` (`0.0036`) en primario. `H6` no co-ocurre con los otros 4 (`p >= 0.14`) | Co-ocurrencia exploratoria; nulo independiente no controla solapamiento lógico |
| Sensibilidad física `U` y alcance `strict_tiers` (`H-015`) | `analisis/23` | Longitudes con `U`: `154/184` (`83.7%`, `−3.89 cm`, `p = 1.37e-21`); grilla `S` vs `L/E` restringida a `U1`+no-`B`: `93/98` (`94.9%`, `AUC = 0.9118`, `p = 2.26e-22`) | Auditado y robusto (corrige alcance) |
| Algoritmo de 10 pasos / tasa `98%` ejecución | `analisis/22` + `H-011` | El texto no enumera 10 reglas computacionales completas; `98%` no es etiqueta observada validable con Benford | No formalizable / no validable |

Los gráficos de la demo cuentan además con [`intervalos_controles_154.csv`](./datos/intervalos_controles_154.csv): límites de los percentiles2,5/97,5 de los conteos nulos de las mismas corridas20/21 (`B=4999`). Se extraen con `python3 app/demo/build_chart_summary.py`, cotejando claves, conteos y medias contra el resumen publicado. Son intervalos descriptivos de los controles, **no** intervalos de confianza de un efecto ni umbrales alternativos a Holm-154. No contienen ejemplos ni datos por cuerda y no modifican los resultados inferenciales.

### 2. Corrección de multiplicidad conjunta (`20 + 21`, 154 contrastes)

Tabla completa de los 154 contrastes agregados en [`datos/resumen_multiplicidad_154.csv`](./datos/resumen_multiplicidad_154.csv) y comparación de referencia del script `14` en [`datos/comparacion_referencia_14.csv`](./datos/comparacion_referencia_14.csv).

| Escenario de resolución Monte Carlo | Piso `p` (mód. `20` / mód. `21`) | Sobreviven Holm por módulo (`110` / `44`) | Sobreviven **Holm-154 conjunto** (`20` / `21` / Total) |
| --- | --- | --- | --- |
| Original (`20: B=4999`, `21: B=1999`) | `0.0002` / `0.0005` | `19` / `7` (`26` total) | `15` / `0` / **`15`** *(piso `0.0005 × 135 = 0.0675` bloquea mecánicamente al mód. `21`)* |
| **Refinamiento Monte Carlo homogéneo (`20: B=4999`, `21: B=4999`)** | `0.0002` / `0.0002` | `19` / `7` (`26` total) | `15` / `6` / **`21`** *(todos con `Holm-154 = 0.0308`)* |

- **Qué revela el refinamiento homogéneo (`B=4999` conservando protocolo, tolerancias y semilla `2026112821`):** elimina la asimetría del piso Monte Carlo sin aflojar ninguna regla. Seis señales fuertes del módulo `21` pasan a `p = 0.0002` (`Holm-154 = 0.0308`), mientras que `todas_limpias | reserva_pareada_terminal | tol. 5%` se refina a `p = 0.0010` (`Holm-44 = 0.0380`, `Holm-154 = 0.1270` — **no** sobrevive Holm-154). En el módulo `20`, cuatro contrastes marginales con `p = 0.0004` (`Holm-110 = 0.0380`) quedan en `Holm-154 = 0.0532` (por encima de `0.05`).
- **Advertencia sobre correlación:** los `21` contrastes que sobreviven `Holm-154` **no son 21 hallazgos independientes**, sino realizaciones correlacionadas (cohortes anidadas `todas` / `protocolo_multibloque` y tolerancias `0/5/10/20%`) de **4 familias morfológicas**: triples iguales, trío igual + mayor (`[1,1,1,1.5]` solo al `20%`), tres pares contiguos distintos (al `20%`) y pareja terminal aproximada.

### 3. Cruces complementarios del Bootcamp (`analisis/25`) y sensibilidad física (`analisis/23`)

Tabla agregada de los cruces de color dual, región y convergencia en [`datos/resumen_cruce_color_region_convergencia.csv`](./datos/resumen_cruce_color_region_convergencia.csv) (`12/12` pruebas unitarias aprobadas en `test_25`, `B = 4999`, semilla `2026112825`):

- **Complementariedad dual cromática (Diapositiva 6):** bajo permutación intra-quipu de colores (conservando composición cromática y posiciones numéricas exactas), **ninguno de los 9 contrastes** muestra enriquecimiento de `:` o `-` en pares adyacentes/terminales iguales (`Holm = 1.0`). En parejas terminales iguales (`32` quipus) ocurre el efecto inverso: agotamiento de `:`/`-` (`10.94%` vs `23.65%`, `p_bilat = 0.0028`, `Holm_bilat = 0.0252`, `CMH OR = 0.342`), coherente con `H-007` (sólidos como `W` en apertura y evitación de `-` en bordes).
- **Contraste regional Sierra vs. Costa / Lima–Ica (§5):** **0/14** contrastes significativos tras controlar tamaño `n_l1` por cuartiles (`Holm >= 0.449`). Lejos de ausentarse en la costa, las parejas terminales aproximadas aparecen en **`24/140` (`17.1%` al 10%)** y **`17/140` (`12.1%` al 5%)** de Lima/Ica, y los `17` casos de tres pares estatales al 20% pertenecen todos a Lima/Ica (`17/165 = 10.3%`). *Límite crítico:* en el universo limpio la Sierra cuenta solo con `N = 19` fichas (`100%` Leymebamba, apenas `5` evaluables en extremos), lo que limita el poder estadístico pero sí impide interpretar una pareja terminal como firma exclusiva de reserva militar serrana.
- **Convergencia de los 5 motivos Bootcamp compatibles (`14` `H6`, `20` triples/trío+mayor, `21` 3 pares/terminal):** la revisión añade **Holm conjunto sobre las 12 pruebas de cola** (`>=2`, `>=3`, `>=4` × dos cohortes × dos variantes), preservando los p crudos y el ajuste previo de 3 por bloque. En `N = 331` limpias, `>=2` (`41` vs `24.92`, **Holm-12 `0.0024`**) y `>=3` (`10` vs `3.79`, **`0.0070`**) superan el nulo independiente; **`>=4` (`2` vs `0.34`: `QU0105`, `QU0413`) no supera la corrección conjunta (`0.164`; el `0.041` anterior solo corregía su bloque)**. Tampoco `>=4` en sensibilidad con triples al 10% (`Holm-12 = 0.0590`). En `149` protocolos multibloque solo `>=2` (`28` vs `19.42`, `Holm-12 = 0.0036`) supera el nulo en primario; `>=3` en sensibilidad da `0.0084`. **Límite del nulo:** permutar motivos independientemente rompe también el solapamiento lógico entre triple y trío+mayor. Por eso este contraste detecta dependencia entre indicadores y no demuestra una arquitectura conjunta del modelo ni evidencia histórica independiente. El diagnóstico por pares `5×5` mantiene que **`H6_orden_local` no co-ocurre por encima del azar con ninguno de los otros 4 motivos** (`p >= 0.14`). Los perfiles individuales son descriptivos: en el **Top 5 de `H-003`**, **`QU0184`** suma `2/5` en primario (`H6` `rho = 0.886` + `3 pares estatales` 20%, y `3/5` con triples al 10%), **`QU0552`** suma `2/5` (triple exacto + pareja terminal), **`QU0051`** `1/5` (pareja terminal), y `QU0242`/`QU0032` `0`.
- **Sensibilidad física `H-015` (`analisis/23_sensibilidad_fisica_bootcamp.py`, `7/7` tests OK):** cuantificada en [`H-015`](../H-015-evidencia-fisica-constructiva-large/README.md) y [`sensibilidad_fisica_alcance_y_u.csv`](../H-015-evidencia-fisica-constructiva-large/datos/sensibilidad_fisica_alcance_y_u.csv). Confirma la discrepancia de alcance en `strict_tiers` del script `19` (`46/153` quipus fuera de `U1` y `1 323` cuerdas `B`), pero al restringir correctamente a `U1` + terminaciones conocidas no-`B`, la grilla `S` vs `L/E` se mantiene en **`93/98` (`94.9%`, `AUC = 0.9118`, `p = 2.26e-22`)** con `U` y **`88/93` (`94.6%`, `AUC = 0.9080`, `p = 5.56e-21`)** sin `U`, y el pre-corte en longitudes con `U` se mantiene en **`154/184` (`83.7%`, `−3.89 cm`, `p = 1.37e-21`)**.

## Cómo reproducirlo

Todas las salidas completas (con ejemplos por ventana y listas privadas de fichas) se escriben exclusivamente en `/tmp/quipu-bootcamp-audit/` y **nunca** en el repositorio público.

```bash
# 1. Auditoría de referencia y tests unitarios (14 y 22)
python3 analisis/22_auditoria_referencia_bootcamp.py
python3 -m unittest discover -s analisis -p 'test_14_*.py'
python3 -m unittest discover -s analisis -p 'test_22_*.py'
python3 -m unittest discover -s analisis -p 'test_24_*.py'

# 2. Corrida corregida del script 14 (y sensibilidad opcional sin U inacabadas)
QUIPU_OUT_DIR=/tmp/quipu-bootcamp-audit/r6-corregida python3 analisis/14_patrones_modelo_huanuco_nulos.py
QUIPU_EXCLUDE_UNFINISHED=1 QUIPU_OUT_DIR=/tmp/quipu-bootcamp-audit/r6-corregida-sin-U-inacabadas python3 analisis/14_patrones_modelo_huanuco_nulos.py

# 3. Categorías locales (B=4999) y arquitectura estatal/espacial (B=1999 protocolo y B=4999 homogéneo)
python3 analisis/20_categorias_locales_bootcamp.py --tests-only
python3 analisis/20_categorias_locales_bootcamp.py
python3 analisis/21_arquitectura_estatal_bootcamp.py --self-test
python3 analisis/21_arquitectura_estatal_bootcamp.py
python3 analisis/21_arquitectura_estatal_bootcamp.py --permutations 4999 --out-dir /tmp/quipu-bootcamp-audit/state-b4999

# 4. Multiplicidad conjunta Holm-154, sensibilidad física H-015 y cruces color/región/convergencia
python3 analisis/24_multiplicidad_conjunta_bootcamp.py
python3 -m unittest discover -s analisis -p 'test_23_*.py'
python3 analisis/23_sensibilidad_fisica_bootcamp.py
python3 -m unittest discover -s analisis -p 'test_25_*.py'
python3 analisis/25_cruce_bootcamp_color_region_convergencia.py
```

## Controles e incertidumbre (¿no es azar?)

- **Separación de hipótesis nulas:**
  - *Agrupación intra-ficha* (permutar valores conocidos íntegros entre posiciones de toda la ficha manteniendo multiconjunto, máscara, `NULL` y tamaños de grupo) evalúa si los motivos se concentran en grupos/ventanas.
  - *Orden intragrupo* (permutar solo dentro de cada grupo) evalúa orden interior; si un motivo (como un triple uniforme en un grupo de tamaño 3) es invariante por construcción al barajado interior, `p = 1` **no refuta su composición** y se registra explícitamente como ficha invariante.
  - *Transporte de grupos compatibles* en `21` evalúa asociación espacial manteniendo intactos vectores de grupo y geometría física.
- **No selección post-hoc de tolerancias ni denominadores:** en `20` y `21` se muestran todas las tolerancias (`0, 5, 10, 20%`); además, la definición de error difiere entre módulos (`max/min - 1` en `20` vs error relativo simétrico `2|a-b|/(|a|+|b|)` en `21`), por lo que sus porcentajes no deben equipararse sin aclararlo.
- **Corrección de convergencia (`25`):** Holm-154 corresponde únicamente a `20+21`. Las colas de convergencia se corrigen aparte sobre los 12 contrastes publicados; los ajustes anteriores de 3 por bloque se conservan en JSON/Markdown y en las notas del CSV. Los diagnósticos de varianza y pares no forman parte de esta corrección ni deben presentarse como evidencia adicional independiente. La multiplicidad no soluciona el solapamiento lógico de motivos.
- **Carácter exploratorio:** toda esta ampliación fue motivada por auditar `Algoritmo Detalle.md` y resultados previos; no es una validación independiente fuera de muestra ni se mezcla con la corrección histórica de 12 pruebas de la Ronda 6 (`script 14`).
- **Controles positivos y sintéticos aprobados:** `6` tests unitarios en `test_14`, `3` en `test_22`, `7` en `test_23`, `3` en `test_24`, `12` en `test_25`, `40` comprobaciones sintéticas en `20` y `self_test` en `21` (incluyendo reconocimiento positivo de las primeras 6 cuerdas y la pareja final del CSV del modelo, invariancia a escala/reversa y respeto a `NULL`).

## Siguientes pasos / notas

- Reorganizar la demo desde el modelo Bootcamp, por autorización del equipo, incorporando positivos, correcciones y negativos. Presentar la convergencia como diagnóstico exploratorio, sin validación individual ni firma unificada con `H6`.

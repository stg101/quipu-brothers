# H-003 — Autopsia forense de QU0552 (PE037), nulo multidimensional y Top 5 consolidado del género de planificación

| Campo | Valor |
| --- | --- |
| **Estado** | 🔵 En validación *(convergencia estadística condicional verificada en Ronda 3; pendiente validación semántica)* |
| **Pregunta guía** | Nivel 1 / Nivel 2 / Nivel 3 |
| **Autor(es)** | Ricardo Yrupailla Meza (equipo Quipu Brothers) |
| **Fecha** | 2026-11-28 *(actualizado tras auditoría de Ronda 3)* |
| **Edición del corpus** | Medium (`quipus.sqlite`) + Large (`quipus.sqlite`) + Modelo Huánuco (`QU1001`) |
| **Quipus involucrados** | Top 5 consolidado: `QU0552` (`PE037`), `QU0184` (`AS172`), `QU0242` (`UR013`), `QU0051` (`AS041`), `QU0032` (`AS031`) — contrastados también: `QU0452`, `QU0505`, `QU0244`; retirado del Top 5: `QU0442` |
| **Uso de IA** | Claude Code (Anthropic), Antigravity / Gemini (Google) y Codex (OpenAI): detector aritmético, auditoría forense en `large`, desciframiento interno, nulo multidimensional (10 000 permutaciones) y análisis de sensibilidad |

> Declarado también por componente en la tabla "Declaración de uso de IA" del [README](../../../../README.md) (bases, sección 9).

## Descripción del patrón

Dentro del universo limpio de **`U2 = 150` `protocolo_multibloque` íntegros en `large/quipus.sqlite`** (y `U1 = 332` no-fragmentarios íntegros; excluyendo `> 25%` rotos y artefactos de [`H-002`](../H-002-taxonomia-y-auditoria-medium-vs-large/README.md)), evaluamos 5 señales observables del género administrativo de planificación/reparto (tasa base limpia recalculada en `Large`: **30.76%**, `2 994 / 9 733` cuerdas intactas):

- **`S1` (Cuotas aritméticas limpias):** `p_binom ≤ 0.001` y `≥ 5` valores distintos (cuota = `m10` o tercio compatible `|3v - 100k| ≤ 2`), o `≥ 60%` divisibles por una base `u ∈ {5..500}`. Tasa marginal en `U2`: `20/150` (`13.3%`).
- **`S2` (Bipartición física por intervalo inter-clúster real):** `next.START_POSITION - prev.END_POSITION ≥ 3.0 cm` y `≥ 2× mediana` con `≥ 4` cuerdas por lado. Tasa en `U2`: `39/150` (`26.0%`).
- **`S3` (Bipartición limpia por dirección de nudos `S ↔ Z`):** exactamente `1` transición y `≥ 5` cuerdas por lado. Tasa en `U2`: `4/150` (`2.7%`).
- **`S4` (Subsidiarias de ajuste verificadas):** `≥ 2` subsidiarias L2 con `0 < sub/padre ≤ 0.30` y padre + hija intactos en `Large`. Tasa en `U2`: `76/150` (`50.7%`).
- **`S5` (Escala y bloques compatibles):** `16 ≤ n_l1 ≤ 65` y al menos un lado con `4–7` grupos o bandas. Tasa en `U2`: `56/150` (`37.3%`).

### Candidato #1: `QU0552` (`PE037` / `KH0567`, Costa Central — Huacho)

Metadatos arqueológicos (`large/quipus.sqlite`): `INVESTIGATOR_NUM = HP037` (colección Hugo Pereyra), `MUSEUM_NUM = MNAAHP 4202`, `PROVENANCE = Costa Central, Huacho`, `NOTES = "1. Expedition Dr. Tello, 1932"`, cordón primario `64.0 cm` en algodón (`CN`), **96% intacto**.

Evidencias verificadas y corregidas tras la auditoría de Ronda 3:

1. **Escala y convergencia multidimensional (`FWER = 0.0127` en `U2`):** exactamente **26 cuerdas L1** (como `QU1001`) + **6 subsidiarias L2** (`90, 40, 50, 50, 20, 10`). Bajo 10 000 permutaciones estratificadas por tamaño, `QU0552` ocupa el **puesto #1 en `U1` (`FWER = 0.0190`) y `U2` (`p_ind = 0.0003`, `FWER = 0.0127`)**, y mantiene **`FWER = 0.0161`** incluso bajo el control conservador que preserva la dependencia `S2/S5` y la disponibilidad de registro `S/Z`.
2. **Densidad aritmética excepcional del 100% (tercios + `m20`):**
   - **16/26** (`61.5%`; `16/25` intactas) son tercios exactos no-m10 de `100/3` y `400/3` (`133/134`, `266/267`, `666/667`, `1334`, `1434`, con `#20–#22 = 666 + 667 + 667 = 2 000` y `G5 = 133 + 267 = 400`).
   - **10/26** (`38.5%`; `9/25` intactas) son múltiplos de `20` (incluyendo **`G4 = [40, 40, 40, 40] = 160`**, único grupo de 4 valores iguales con 4 colores distintos `R0, RL, BG, W:RM`).
   - *Precisión de Ronda 3:* otros quipus grandes tienen conteos absolutos altos de valores compatibles con tercios a baja densidad (p. ej. `QU0094`: `31/233 = 13.3%`), pero **ningún otro quipu iguala la pureza combinada del 100%** de `QU0552` (`p_mezcla_fichas = 7.11e-9` incluso permitiendo heterogeneidad entre piezas). Se **retira** la hipótesis de "`×3 ≈ 28 000`" (control nulo: el `14.2%` de las fichas cae a `≤ 0.2%` de un millar tras `×3` por azar).
3. **Bipartición limpia por dirección de nudos `S → Z` + salto vertical + arquitectura `13R / 13V`:**
   - **Dirección de nudos:** `#1–#17` son `100% S` (centenas `2.5–4.0 cm`, unidades `9.5–11.5 cm`) y `#18–#26` son `100% Z` (centenas `5.5–7.0 cm`, unidades `16.5–17.5 cm`; `VSHIFT_1s = +6.0 cm`, `AUC = 1.0`). Bajo barajado de etiquetas `17 S` y `9 Z`, `1` sola transición tiene `p_exacto = 6.40e-7`. `TWIST` es `100% S` en las 26 cuerdas: el cambio es **puramente de dirección de nudos**.
   - **Geometría exacta del tramo de `9.3 cm` (corrección de Ronda 3):** en `okr_cord_cluster`, `9.3 cm` (`9.7 → 19.0 cm`) es el **ancho del clúster G6 (`#15–#16`)**, no el intervalo inter-clúster `G6→G7` (`19.0 → 19.5 cm = 0.5 cm`). Si `START`/`END` localizan los dos anclajes de G6, el gran espacio físico interno ocurre entre `#15` y `#16` (`4 320 | 4 999`, `15 | 11` cuerdas), escalonado a 2 cuerdas del giro `S→Z` (`#17→#18`, `5 252 | 4 067` = `56.4% | 43.6%`).
   - **Anclaje `ATTACHMENT` (`13 R / 13 V`):** `8 V` puras consecutivas en `G2–G4` (`#5–#12`), alternancia `R-V×3` en `G5–G6+#17–#18`, y `7/8 R` en la cola `Z` (`#19–#26`).
4. **Reconstrucción forense del cierre `#23–#26`:** las **únicas 3 cuerdas rotas (`B`)** entre las 32 del quipu (`#25 = 300`, `sub #25 = 20`, `sub #26 = 10`) están cortadas exactamente a **`8.0 cm`**, truncando el clúster de 5 nudos (`6.5–7.0 cm`): el cierre intacto sugiere **`4 × (500 + 50 sub = 10% exacto)`**, cerrando en `#26 = 500 (W:KB)` y con 4 pares `W → MB` (`p_exacto_cualquier_pos = 0.00234`, aunque no supera Bonferroni sobre `U2` tras selección a posteriori).

### Límites honestos y condicionalidad (por qué sigue 🔵 En validación)
- **Dependencia de `S3` (`S→Z`):** al retirar `S3`, `QU0552` pasa a **#2** de `U2` (`FWER = 0.427`) y `QU0184` sube a **#1** (`FWER = 0.419`). `QU0184` tiene dirección `U` (no registrada en Ascher, no ausencia física).
- **Sin validación semántica ni fuera de muestra:** `cos(H6) = 0.902` no valida las proporciones exactas de Huánuco y no hay mapeo semántico probado de sus 6 grupos a los 6 oficios locales. El `FWER = 0.0127` valida convergencia **condicional al protocolo congelado**, no una prueba independiente de la selección exploratoria previa.

## Evidencia — Top 5 consolidado tras sensibilidad en 18 configuraciones (Pregunta 2)

Tablas derivadas: [`datos/sensibilidad_top5_ronda3.csv`](./datos/sensibilidad_top5_ronda3.csv) y [`datos/top8_protocolos_vs_huanuco.csv`](./datos/top8_protocolos_vs_huanuco.csv).

| # | Quipu (Alias) | Procedencia / Integridad | Presencia Top 5 (18 conf.) | Evidencia verificada (`Medium` + `Large`) | Límites honestos |
| --- | --- | --- | :---: | --- | --- |
| **1** | **`QU0552`** (`PE037`) | Huacho (Costa Central) · **96%** | **18 / 18** (#1 con `S/Z`, #2 sin) | 26 cuerdas, densidad 100% tercios+`m20` (`p_mix=7.1e-9`), `S×17→Z×9` (`p=6.4e-7`) + salto vertical `AUC=1.0`, `13R/13V` por bloques, `5/6` subs ajuste, reconstrucción `#25` rota a 8 cm, `FWER = 0.0127`. | `9.3 cm` es ancho de G6 (`G6→G7 = 0.5 cm`); FWER depende de `S3`; sin mapeo semántico de 6 oficios. |
| **2** | **`QU0184`** (`AS172`) | Pachacamac · **97%** | **18 / 18** (#1 sin `S/Z`, #2 con) | `n=32`, gap inter-clúster real **`32.0 cm`**, B1 `100% m10` / `85% u=20`, pares simétricos (`1000/1000`, `620/620`, `500/500`, `200/200`), **desciframiento contable verificado en [`H-004`](../H-004-desciframiento-interno-y-variables-constructivas-large/README.md): `#2 = 23 500 (MB)` ≈ 17 subs `MB = 23 204` (`98.7%`)**. | Dirección de nudos `U` (no registrada); cabecera `#1 = 14 430 (W)` vs `ΣW = 12 327` (`85.4%`) no cierra; escala muy alta. |
| **3** | **`QU0242`** (`UR013`) | **Leymebamba (Sierra Norte)** · **92%** | **18 / 18** | Gap real `5.5 cm` (`44% \| 56%`), bipartición de anclaje casi pura `7R \| 14V \| 1R`, subs L2+L3, y **físicamente atado por un nudo en el cordón principal a `QU0241` (`UR12`) y `QU0244` (`UR15`, `6R\|45V\|11R`)** (archivo de Chachapoyas). | Valores empíricos sin base decimal limpia (`S1 = 0`). |
| **4** | **`QU0051`** (`AS041`) | MNAAHP Lima · **97%** | **10 / 18** | `n=32`, **4 señales (`S1,S2,S4,S5`)**, gap real `6.0 cm` (`46.4% \| 53.6%`), `u=5 (60%) / m10=53%`, `5/18` subs de ajuste (`30/460`, `20/70`), 6 colores. | Semi-seriación leve (`LD` abre 9 de 10 grupos); dirección `U`. |
| **5** | **`QU0032`** (`AS031`) *(alternativa: `QU0452`)* | Peabody Harvard · **82%** | **5 / 18** (`QU0452`: 6/18) | **Triple cerradura constructiva alineada** (`KDIR Z→S @33 == VSHIFT_10s -8.5 cm AUC=1.0 @33` + salto cromático `W→LB\|W` + gap `15.0 cm` dividiendo `3 \| 6` grupos), suma `2 020`, `4` señales. | Valores empíricos (`m10 = 24%`); puesto sensible a retirar `S3`. *(Mención constructiva: `QU0505`, única `17R→15V` pura.)* |

*Retirado del Top 5 tras Ronda 3:* **`QU0442` (`UR219`, Ica)** — aunque sus múltiplos de 10/60 son genuinos en `Large`, aparece **0/18 veces** en sensibilidad (`2` señales, `0` subs) y la autopsia de Ronda 3 confirma que es un inventario repetitivo (`38×60 = 2 280`) sin cierre contable interno.

## Cómo reproducirlo

```bash
python3 analisis/02_detector_planificacion.py
python3 analisis/03_taxonomia_y_auditoria_large.py
python3 analisis/04_nulo_multidimensional.py
python3 analisis/05_desciframiento_interno.py
python3 analisis/06_variables_constructivas_large.py
```

## Controles e incertidumbre (¿no es azar?)

- **Exceso global de convergencia (`≥ 4` señales):** en `U2` se observan **5 fichas vs `1.543` esperadas** (`p = 0.0077`, `Bonferroni-6 = 0.0462`); bajo el control que preserva `S2/S5` juntas y estratifica por disponibilidad `S/Z`, se esperan `2.168` (`p = 0.0261`, `Bonferroni-3 = 0.0783`). Ninguna ficha cumple las 5 señales estrictas simultáneamente.
- **Evaluación transparente:** los `FWER` controlan el rastreo sobre todo el universo `U1`/`U2`, pero no la elección exploratoria de variables entre Rondas 1 y 3. Por ello se reportan explícitamente tanto el escenario con `S3` (`FWER = 0.0127`) como sin `S3` (`FWER = 0.427`).

## Siguientes pasos / notas

- Profundizar en el **paquete vinculado de Leymebamba (`QU0242`–`QU0241`–`QU0244`)** y en el contraste **planificado vs ejecutado** en `QU0184` (subsidiarias `MB` vs cuerdas `W`) y `QU0552`.

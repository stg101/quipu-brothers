# H-011 — Árboles contables multicolores (`Padre L1 = ∑ Hijas L2`) y microestructura interna de cuotas por categoría

| Campo | Valor |
| --- | --- |
| **Estado** | 🟢 Validado |
| **Pregunta guía** | Nivel 1 y Nivel 3 |
| **Autor(es)** | Quipu Brothers (con apoyo de Antigravity / Gemini) |
| **Fecha** | 2026-11-28 |
| **Edición del corpus** | Large (`large/quipus.sqlite`, `373` fichas íntegras limpias `U1` con `L1 ≥ 10`, `frac_broken ≤ 0.25` y sin los 9 artefactos de `H-002`; script [`analisis/14_ronda6_categorias_locales_arboles_y_constructivo.py`](../../../../analisis/14_ronda6_categorias_locales_arboles_y_constructivo.py)) |
| **Quipus involucrados** | Árboles `L1 = ∑ L2`: `QU0333` (`UR113`, Nazca), `QU0246` (`UR017`, Leymebamba), `QU0427` (`UR204`), `QU0142` (`AS130`, Lima), `QU0276` (`UR053E`); microestructura de cuotas/cuartetos: `898` grupos multicolores limpios y `38` quipus con cuartetos `ABAB` (`QU0041`, `QU0033`, `QU0007`, `QU0059`) |
| **Uso de IA** | Antigravity / Gemini (Google): pruebas permutacionales de árboles jerárquicos (5 000 permutaciones por ficha), evaluación de cascadas `L2 → L3` y controles intra-grupo / por desplazamiento circular de acoplamiento color–cuota. |

> Declarado por componente en la tabla "Declaración de uso de IA" del [README](../../../../README.md) (bases, sección 9).

## Descripción del patrón

Este hallazgo resuelve dos preguntas abiertas sobre cómo se codifican internamente las **categorías y sub-categorías locales**:

1. **Por qué [`H-008`](../H-008-reconciliacion-contable-y-partida-doble/README.md) solo detectó un caso monocromático de `Padre = ∑ Hijas` (`QU0270`) — y qué ocurre al permitir sub-categorías multicolores:**
   - En `large/quipus.sqlite` (excluyendo los 9 artefactos de `H-002`), en **`10 168 de 12 654` pares padre–subsidiaria (`80.35%`) la subsidiaria cambia intencionalmente de color respecto de su cuerda padre** —tal como en Huánuco (`150 KB → +10 BL, +20 BL`)— porque el color de cada subsidiaria identifica una **sub-categoría distinta**.
   - Al evaluar la suma de **todas** las hijas directas de cada padre (`L1 == ∑ propias hijas L2` completas), emergen **`382` igualdades exactas** en el corpus (`p = 0.0010` frente al nulo intra-ficha; `82` con `≥ 2` hijas vs `52.5` nulo, `p = 0.0010`) y **cinco quipus íntegros limpios (`U1`) altamente significativos (`p ≤ 0.0018`, 5 000 permutaciones)** encabezados por **`QU0333` (`UR113`, Nazca)**, donde **`16` cuerdas principales se descomponen exactamente en `2` a `7` subsidiarias de distintos colores** (p. ej. `#152 RB = 54 == 3(W) + 10(AB) + 1(RB-AB) + 10(RB) + 30(KB)` y `#160 RB = 32 == 1(GG) + 3(AB) + 12(RB:W) + 2(0G:AB) + 11(MB) + 3(W)`).
   - **Límite jerárquico verificado (`L2 → L3`):** en el tercer nivel (`135` cuerdas `L2` con `≥ 2` hijas `L3`), la igualdad `L2 == ∑ L3` solo ocurre **`2` veces (`1.5%`)**. La partición contable por subsidiarias es un mecanismo de **un solo escalón (`categoría L1 → sub-categorías L2`)**, no recursivo indefinidamente.
2. **Microestructura de cuotas laborales tipo Huánuco dentro de grupos físicos limpios (`U1`):**
   - En el bloque local de Huánuco (`QU1001`), las categorías internas agrupan cuerdas del **mismo color con cuotas idénticas** (`Artesanos [40,40,40]`, `Productores [40,40,40,60]`) o **cuartetos periódicos `A, B, A, B`** (`Cat. 1 Extractores [120, 60, 120, 60]`).
   - En los **`898` grupos multicolores de las `373` fichas limpias `U1`** (`7 112` pares adyacentes), dos cuerdas vecinas del **mismo color** dentro de un mismo grupo portan **exactamente la misma cuota (`v_i = v_{i+1}`)** en **`15.28%`** de los pares frente a **`13.66%`** cuando cambian de color dentro del mismo grupo (`Δ = +1.62` puntos observados vs **`−1.58` puntos** esperados bajo permutación intra-grupo: exceso neto de **`+3.20` puntos, `p = 0.0005`**, `0/2 000` permutaciones; y bajo desplazamiento circular en grupos completos `≥ 4`, `p = 0.0064`, consistente en `14/18` museos).
   - Asimismo, los **cuartetos periódicos `A, B, A, B` dentro de un mismo grupo** aparecen **`98` veces en `38` quipus limpios `U1`** (`102` en todo el corpus vs `48.2` al permutar en la ficha, `p = 0.0020`, y vs `72.6` al permutar dentro del mismo grupo, **`p = 0.0040`**).

## Evidencia

Tabla derivada en [`datos/arboles_l1_suma_l2_multicolor.csv`](./datos/arboles_l1_suma_l2_multicolor.csv).

### Quipus íntegros limpios (`U1`) con desglose exacto `Padre L1 = ∑ Hijas L2` (`p ≤ 0.002`, 5 000 perms)

| Ficha | Alias | Procedencia | Padres eval. | `L1 == ∑ L2` exactos | Con `≥ 2` hijas | `p` (perm. padres) | `p` (perm. L1) | Ejemplos verificados |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| **`QU0333#1`** | `UR113` | Nazca | 102 | **19 (18.6%)** | **16** | **0.0002** | **0.0002** | `#152(RB)=54 == [3+10+1+10+30]`; `#160(RB)=32 == [1+3+12+2+11+3]` |
| **`QU0427#1`** | `UR204` | _(s.p.)_ | 15 | **6 (40.0%)** | 1 | **0.0002** | **0.0002** | `#4(W)=17 == [3+14]`; `#16(AB)=6 == [6]` |
| **`QU0246#1`** | `UR017` | Leymebamba | 22 | **15 (68.2%)** | 0 | **0.0002** | **0.0002** | `15/22` espejos exactos padre–subsidiaria (`1, 10, ...`) |
| **`QU0142#1`** | `AS130` | Lima | 12 | **7 (58.3%)** | 0 | **0.0012** | **0.0018** | `7/12` correspondencias exactas `L1 == L2` |
| **`QU0276#1`** | `UR053E` | _(s.p.)_ | 35 | **7 (20.0%)** | 0 | 0.0106 | **0.0012** | `7/35` correspondencias exactas |

## Cómo reproducirlo

```bash
python3 analisis/14_ronda6_categorias_locales_arboles_y_constructivo.py
```

## Controles e incertidumbre (¿no es azar?)

- **Filtro automático contra conteos triviales:** permutar contra `all_l1` de la misma ficha descarta automáticamente piezas donde `1 == 1` o `2 == 1+1` ocurrirían por saturación de valores bajos (por eso `QU0333` con sumas `11, 32, 54` alcanza `p = 0.0002` con `16` árboles multi-hija).
- **Por qué el nulo intra-grupo de `Δ(igual cuota)` es negativo (`−1.58` puntos):** en un grupo finito con valores repetidos y corridas del mismo color, sin acoplamiento real las corridas consumen pares del mismo tamaño de muestra de forma simétrica salvo sesgo por estructura de corridas; comparar el observado (`+1.62` pts) contra la distribución permutada exacta dentro de cada grupo (`0/2 000` réplicas alcanzan `+1.62`) elimina cualquier sesgo algebraico o de frontera de grupo.

## Siguientes pasos / notas

- Destacar **`QU0333` (`UR113`, Nazca)** junto con **`QU0270`** (`H-008`) como prueba directa de que las ramas subsidiarias codifican desgloses sub-categoriales multicolores exactos frente al régimen modulador decimal (`150[+10], 150[+20]`) de Huánuco.

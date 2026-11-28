# H-004 — Desciframiento contable interno de QU0184, censo constructivo en Large y paquete vinculado de Leymebamba

| Campo | Valor |
| --- | --- |
| **Estado** | 🟢 Validado |
| **Pregunta guía** | Nivel 1 / Nivel 2 / Nivel 3 |
| **Autor(es)** | Ricardo Yrupailla Meza (equipo Quipu Brothers) |
| **Fecha** | 2026-11-28 |
| **Edición del corpus** | Medium (`quipus.sqlite`) + Large (`quipus.sqlite`: `okr_cord`, `okr_knot`, `okr_knot_cluster`, `okr_cord_cluster`, `okr_khipu_main`) |
| **Quipus involucrados** | `QU0184` (`AS172`), `QU0552` (`PE037`), `QU0032` (`AS031`), `QU0452` (`UR230`), `QU0374`, `QU0505` (`UR282`), `QU0345`, `QU0242` (`UR013`), `QU0241` (`UR012`), `QU0244` (`UR015`) |
| **Uso de IA** | Claude Code (Anthropic) y Antigravity / Gemini (Google): desciframiento contable de cabeceras/subsidiarias y censo completo de variables constructivas (`ATTACHMENT`, `TWIST`, `FIBER`, `KDIR`, saltos verticales) en `large/quipus.sqlite` |

> Declarado también por componente en la tabla "Declaración de uso de IA" del [README](../../../../README.md) (bases, sección 9).

## Descripción del patrón

Al ir más allá de los valores y colores de `Medium` e inspeccionar las variables físicas y constructivas de `large/quipus.sqlite` (siguiendo la observación explícita de Alejo Rojas en `presentacion.md` sobre mecanismos de articulación y variables constructivas vs. informativas), obtuvimos tres resultados concretos y verificables:

1. **Desciframiento contable directo en `QU0184` (`AS172`, Pachacamac):**
   - La segunda cuerda de cabecera **`#2 = 23 500` (color `MB`)** totaliza casi exactamente las **17 subsidiarias de color `MB`** colgadas del cuerpo principal: **`Σ subs MB = 23 204`** (**98.7%**, diferencia `−296`).
   - En contraste, la primera cabecera `#1 = 14 430` (`W`) frente a la suma de cuerdas L1 `W` (`12 327`, `85.4%`) **no cierra limpio**. Esto demuestra un mecanismo contable verificado de **cuerda-suma paralela por color** en `QU0184` (candidato #2 global y #1 sin `S/Z`).

2. **Censo de variables constructivas ocultas sobre los `153` `protocolo_multibloque` íntegros limpios (`281` no-fragmentarios íntegros):**
   - **`TWIST` (`S`/`Z`), `FIBER` y `AXIS_ORIENTATION`:** **`0` biparticiones limpias ni casi limpias en los 281 quipus íntegros**. La torsión de cuerda es un marcador de taller/sitio (p. ej. `QU0505`, `QU0506` y `QU0510` en Armatambo son `100% Z`), no un divisor administrativo interno.
   - **Anclaje `ATTACHMENT` (`R` recto vs. `V` verso):** solo **`2` de 153** protocolos tienen una bipartición `100%` pura (`tr = 1`, `≥ 4/lado`): **`QU0505`** (`UR282`, Armatambo: **`17 R → 15 V`**, `TWIST = Z`, salto vertical `+8.0 cm`, `AUC = 1.0`, y cierre simétrico aislado `G5 = [10, 10, 10, 10]` en `GG:W`) y **`QU0345`** (`11 V → 12 R`). Además, `QU0552` presenta una arquitectura `13 R / 13 V` por sub-bloques (`8 V` puras en `G2–G4`, `7/8 R` en la cola `Z`).
   - **Dirección de nudos `S ↔ Z` + triple cerradura constructiva:** bajo dirección mayoritaria de nudos por cuerda, solo **4 quipus** tienen `1` transición limpia sin acoplamiento universal a `TWIST`/`ATTACHMENT` (`QU0552`, `QU0032`, `QU0452`, `QU0062` — rasgo real pero raro y heterogéneo, no una ley universal `hanan/hurin`). Sin embargo, al exigir **alineación (`≤ 2` cuerdas) entre bipartición constructiva (`R↔V` o `S↔Z`) y salto vertical de nudos dentro del mismo orden decimal (`AUC ≥ 0.85`)**, sobreviven únicamente **4 de 153 protocolos**: **`QU0552`**, **`QU0032`**, **`QU0452`** y **`QU0374`**.

3. **Archivo físico vinculado de Sierra Norte (Leymebamba / Chachapoyas):**
   - Los tres quipus de Leymebamba que emergieron independientemente en nuestros filtros — **`QU0242` (`UR013`, 18/18 en sensibilidad, `7R|14V|1R`)**, **`QU0241` (`UR012`, gap `8.5 cm`, `20/44` subs)** y **`QU0244` (`UR015`, `6R|45V|11R`, `9/11` subs)** — están **físicamente atados juntos por un nudo en el cordón principal** según la nota original de `okr_khipu_main` (*"nudo con hilo que une khipu 257D con 257C y F"*). Esto confirma un conjunto documental real de Sierra para análisis comparativo frente al modelo de Huánuco.

## Evidencia

Tabla resumen del censo constructivo en [`datos/censo_constructivo_large.csv`](./datos/censo_constructivo_large.csv).

| Variable constructiva (`large/quipus.sqlite`) | Cobertura en `153` protocolos limpios | Biparticiones limpias (`tr = 1`, `≥ 4/lado`) | Ejemplos verificados | Interpretación |
| --- | ---: | ---: | --- | --- |
| `TWIST` (torsión de cuerda) | 117 | **0** (0 en 281) | Armatambo (`QU0505/06/10` 100% `Z`) | Rasgo de taller/sitio, no divisor interno |
| `FIBER` / `AXIS_ORIENTATION` | 78 / 73 | **0** (0 en 281) | — | No actúan como divisores bipartitos |
| `ATTACHMENT` (`R ↔ V`) | 98 | **2** (+2 casi limpias) | `QU0505` (`17R→15V`), `QU0345` (`11V→12R`), `QU0242` (`7R\|14V\|1R`) | Divisor constructivo muy raro pero nítido |
| `okr_knot.DIRECTION` (`S ↔ Z`) | 114 | **4** (`tr = 1`, `≥ 5/lado` en `proto`) | `QU0552`, `QU0032`, `QU0452`, `QU0094` | Rasgo real y raro; sin acoplamiento universal |
| Salto vertical de nudos alineado (`≤ 2` crds) con `R↔V` o `S↔Z` | 153 | **4** (`2.6%`) | **`QU0552`**, **`QU0032`**, **`QU0452`**, **`QU0374`** | Triple cerradura física muy discriminante |

## Cómo reproducirlo

```bash
python3 analisis/05_desciframiento_interno.py
python3 analisis/06_variables_constructivas_large.py
```

## Controles e incertidumbre (¿no es azar?)

- En `QU0184`, el cierre `#2 = 23 500 (MB)` vs `Σ subs MB = 23 204` (`98.7%`) se verificó sumando exactamente cada una de las 23 subsidiarias separadas por color (`MB: 23 204 [n=17]`, `DB: 16 [n=2]`, `BG: 12 [n=1]`, `W: 8 [n=3]`).
- El censo de `TWIST`, `FIBER`, `ATTACHMENT` y `DIRECTION` distingue explícitamente dato faltante (`U`/nulo) de ausencia de transición, reportando siempre la cobertura real de cada variable.
- La hipótesis de que `S↔Z` sea una regla universal `hanan/hurin` queda **refutada** por la evidencia del corpus (4 casos limpios y heterogéneos sin acoplamiento universal a grupo/gap/anclaje).

## Siguientes pasos / notas

- Investigar si el paquete vinculado **`QU0241`–`QU0242`–`QU0244`** de Leymebamba (Chachapoyas) guarda relaciones de suma o reparto entre las tres piezas (p. ej. planificación vs. ejecución o sub-unidades administrativas).
- Evaluar en `QU0184` si la diferencia de `−296` entre `23 500` y `23 204` corresponde a una cuerda rota/subsidiaria faltante o a ejecución parcial frente a cuota planificada.

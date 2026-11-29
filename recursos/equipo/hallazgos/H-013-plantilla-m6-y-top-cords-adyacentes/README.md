# H-013 — Plantilla panregional `M = 6` (control anti-museo + subsidiarias) y `Top Cords` (`T`) sumadoras adyacentes

| Campo | Valor |
| --- | --- |
| **ID** | `H-013` |
| **Estado** | 🟢 Validado (re-validado con controles estrictos) |
| **Pregunta guía** | Nivel 1 y Nivel 3 |
| **Autor(es)** | David Yrupailla Meza (exploración inicial) · Ricardo Yrupailla Meza (re-validación estricta y consolidación) |
| **Fecha** | 2026-11-28 |
| **Corpus / edición** | Open Quipu **Large** (`large/quipus.sqlite`, universo limpio `U1 = 373` fichas con `n_l1 >= 10`, `frac_broken <= 0.25` y sin los 9 artefactos de `H-002`; `NULL != 0`) |
| **Script reproducible** | [`analisis/19_m6_topcords_arboles_y_constructivo.py`](../../../../analisis/19_m6_topcords_arboles_y_constructivo.py) (complementado por [`analisis/15_subsidiarias_topcords_noknots_pares.py`](../../../../analisis/15_subsidiarias_topcords_noknots_pares.py)) |
| **Uso de IA** | Antigravity / Gemini (Google): exploración inicial de `M = 6` / `Top Cords`, auditoría del bug de adyacencia en `script 15`, diseño del control anti-museo (`1` quipu por museo) y prueba permutacional estricta solo-adyacente en `U1`. |

> Declarado por componente en la tabla "Declaración de uso de IA" del [README](../../../../README.md) (bases, sección 9).

## Resumen

En [`H-001`](../H-001-jerarquia-magnitudes-y-controles-nulos/README.md) demostramos que la *frecuencia bruta* de grupos de tamaño 6 en todo el corpus no supera un control de conglomerados (`p = 0.187`). Sin embargo, al evaluar dos pruebas estructurales independientes sobre el universo íntegro limpio **`U1` (`373` fichas)**, emerge una arquitectura tabular estandarizada de **6 ranuras posicionales (`M = 6`) coronadas por `Top Cords` adyacentes**:

1. **Convergencia posicional panregional en `M = 6` — sobrevive control anti-museo y se confirma con subsidiarias:**
   - En las **`20` fichas limpias `U1`** con `k >= 3` grupos completos de 6 cuerdas colgantes (`okr_classification NOT IN ('T','M','K')`), la correlación posicional media entre quipus distintos alcanza **`mean r = 0.1632`** frente a `0.0001` al permutar las 6 ranuras dentro de cada ficha (`2 000` permutaciones, **`p = 0.0010`**).
   - **Control anti-museo (1 único quipu por museo, `N = 13` museos):** la señal **sobrevive** sin depender de pares del mismo museo (`mean r = 0.1270`, **`p = 0.0225`**).
   - **Clúster coherente (`9` fichas limpias con `r >= 0.75` al centroide `[6.1%, 19.4%, 10.5%, 45.7%, 8.9%, 9.5%]`):** une Ica (`QU0061`), Santa (`QU0310`, `QU0312`), Paracas (`QU0342`, `QU0343`), Nazca (`QU0421`) y colecciones MNAAHP/NMAI/AMNH (`QU0054`, `QU0006`, `QU0211`).
   - **Prueba estructural independiente de subsidiarias (`L2`):** en los **`9 de 9` quipus limpios del clúster (`100%`)**, las subsidiarias se concentran en las ranuras centrales `2–4` (`[1, 50, 62, 56, 20, 3]` → **`168 / 192 = 87.5%`**), probando por una variable completamente independiente del valor que las 6 posiciones representan categorías diferenciadas.

2. **`Top Cords` (`okr_classification = 'T'` o `okr_level < 0`) como sumadoras estrictamente adyacentes sobre `M = 6`:**
   - **Hallazgo técnico / corrección de [`H-010`](../H-010-patrones-huanuco-subsidiarias-noknots-y-pares/README.md) y unificación con [`H-008`](../H-008-reconciliacion-contable-y-partida-doble/README.md):** en Open Quipu, las `Top Cords` (`377` cuerdas en `43` quipus, incluyendo `116` con `okr_level = 1, okr_classification = 'T'`) **nunca (`0/82`)** comparten `okr_group_id` con el grupo que totalizan; van registradas como grupo unitario (`len(G) = 1`) inmediatamente adyacente (`recorded_order = min_ord − 1` o `max_ord + 1`). Esto explica por qué la versión inicial del `script 15` había reportado `1/28` y revela que las "cuerdas-resumen aisladas `len(G) = 1`" de `H-008` (`QU0343`, `QU0389`, `QU0007`, `QU0006`) son en realidad `Top Cords`.
   - **Prueba permutacional estricta solo-adyacente en `U1` (`23` fichas limpias, `127` Top Cords adyacentes con valor positivo):** **`46 / 127` (`36.2%`) igualan exactamente la suma de su grupo físicamente adyacente**, frente a **`3.30`** esperadas al permutar los valores colgantes dentro de cada ficha (`2 000` permutaciones, **`p = 0.0005`**).
   - **Enriquecimiento extremo en `M = 6`:** de esas **`46`** sumas exactas adyacentes en `U1`, **`32` (`69.6%`)** coronan grupos de exactamente **`M = 6`** (frente a `12.80%` de tasa base en todos los grupos `U1`, binomial **`p = 1.01 × 10⁻¹⁸`**, y frente a `32.75%` dentro de esas mismas `23` fichas con Top Cords, binomial **`p = 3.57 × 10⁻⁷`**). *(Nota descriptiva fuera de `U1`: `QU0106` de Pachacamac —excluido de `U1` por `frac_broken = 0.32`— también suma `6/8` Top Cords adyacentes exactas sobre grupos `M = 6`.)*

## Evidencia cuantitativa

Tabla completa por ficha en [`datos/m6_y_top_cords_limpios.csv`](./datos/m6_y_top_cords_limpios.csv).

### Quipus limpios `U1` con `Top Cords` sumadoras adyacentes exactas sobre `M = 6`

| Quipu | KH | Procedencia | Museo | `Tops` ady. exactas / eval. | Exactas en `M = 6` | `r` centroide `M=6` |
| --- | --- | --- | --- | ---: | ---: | ---: |
| `QU0211` | `KH0217` | _(s.p.)_ | AMNH (Nueva York) | `7 / 12` | **7** | `0.875` |
| `QU0054` | `KH0055` | _(s.p.)_ | MNAAHP (Lima) | `6 / 11` | **6** | `0.966` |
| `QU0342` | `KH0358` | Paracas | Världskulturmuseet (Suecia) | `6 / 17` | **6** | `0.974` |
| `QU0343` | `KH0359` | Paracas | Världskulturmuseet (Suecia) | `4 / 8` | **4** | `0.992` |
| `QU0006` | `KH0007` | _(s.p.)_ | NMAI (EE. UU.) | `3 / 6` | **3** | `0.987` |
| `QU0007` | `KH0008` | _(s.p.)_ | NMAI (EE. UU.) | `3 / 10` | **2** | `0.476` |
| `QU0269` | `KH0277` | Pueblo Libre, Lima | Museo Larco (Lima) | `2 / 4` | **1** | `-0.256` |
| `QU0001` | `KH0002` | _(s.p.)_ | NMAI (EE. UU.) | `1 / 2` | **1** | `0.921` |
| `QU0004` | `KH0005` | _(s.p.)_ | NMAI (EE. UU.) | `1 / 1` | **1** | `0.921` |
| `QU0310` | `KH0323` | Santa | Temple Radicati (Lima) | `1 / 9` | **1** | `0.962` |

## Límites e interpretación honesta

- **Distinto del reparto laboral de Huánuco (`QU1001`):** el centroide costero `M = 6` tiene sus máximos en las ranuras `4` (`45.7%`) y `2` (`19.4%`), no en las ranuras `2` y `1` del reparto laboral de Huánuco (`[26.1%, 31.9%, 17.4%, 13.0%, 2.9%, 8.7%]`), y `QU1001` no registra `Top Cords`. Esto documenta una **rama tabular estandarizada de 6 categorías con totalización vertical (`Top Cords`)** complementaria a los protocolos multibloque de planificación (`H-003`).
- Al exigir **adyacencia física estricta** (`recorded_order = min_ord − 1` o `max_ord + 1`) y filtrar a **`U1` limpio**, se eliminan coincidencias accidentales con grupos remotos y quipus rotos (`QU0106`, `QU0229`, `QU0409`), haciendo la prueba mucho más conservadora y robusta que un emparejamiento contra cualquier grupo del quipu.

## Cómo reproducir

```bash
python3 analisis/19_m6_topcords_arboles_y_constructivo.py
```

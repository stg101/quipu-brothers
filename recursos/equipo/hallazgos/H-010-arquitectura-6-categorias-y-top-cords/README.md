# H-010 — Arquitectura contable de las 6 categorías locales (`M = 6`): convergencia panregional y cuerdas superiores totalizadoras (`Top Cords`)

| Campo | Valor |
| --- | --- |
| **Estado** | 🟢 Validado |
| **Pregunta guía** | Nivel 1 y Nivel 3 |
| **Autor(es)** | Quipu Brothers (con apoyo de Antigravity / Gemini) |
| **Fecha** | 2026-11-28 |
| **Edición del corpus** | Medium + Large (`quipus.sqlite`, 588 fichas KH, 52 706 cuerdas; script [`analisis/14_ronda6_categorias_locales_arboles_y_constructivo.py`](../../../../analisis/14_ronda6_categorias_locales_arboles_y_constructivo.py)) |
| **Quipus involucrados** | `22` fichas con `Top Cords` sumadoras exactas (`15` sobre `M = 6`: `QU0001`, `QU0002`, `QU0003`, `QU0004`, `QU0006`, `QU0007`, `QU0054`, `QU0106`, `QU0211`, `QU0229`, `QU0269`, `QU0310`, `QU0342`, `QU0343`, `QU0409`) + familia panregional `M = 6` (`QU0061`, `QU0312`, `QU0421`, `QU0233`, `QU0311`, `QU0314`, `QU0410`, `QU0473`, `QU0262`) |
| **Uso de IA** | Antigravity / Gemini (Google): barrido de cuerdas superiores (`okr_classification = 'T'` y `okr_level = -1`), pruebas permutacionales intra-ficha (2 000 permutaciones), enriquecimiento binomial por tamaño `M` y contraste vectorial entre grupos. |

> Declarado por componente en la tabla "Declaración de uso de IA" del [README](../../../../README.md) (bases, sección 9).

## Descripción del patrón

En [`H-001`](../H-001-jerarquia-magnitudes-y-controles-nulos/README.md) se demostró que la *frecuencia bruta* de grupos de tamaño 6 en todo el corpus no supera por sí sola un control de conglomerados (`p = 0.187`). Sin embargo, al cruzar la **estructura jerárquica de cuerdas superiores (`Top Cords`)**, las **subsidiarias** y la **correlación posicional inter-quipu**, emerge una arquitectura contable de **6 categorías locales (`M = 6`)** con evidencia estadística extrema:

1. **Las `Top Cords` (`T` / `L = -1`) totalizan abrumadoramente grupos de `M = 6` categorías:**
   - De las `190` cuerdas superiores con valor positivo en `34` fichas del corpus, **`79` (`41.6%`) igualan exactamente la suma de un grupo colgante** de la misma ficha (`112`, `58.9%`, dentro de `±1%`), frente a **`23.71`** esperadas al permutar valores dentro de cada ficha (**`p = 0.0005`**, `0/2 000` simulaciones). En `52/79` (`65.8%`) la cuerda superior está registrada en posición inmediatamente adyacente (`recorded_order = min_ord − 1` o `max_ord + 1`) al grupo que totaliza.
   - Aunque los grupos de tamaño `M = 6` representan apenas el **`12.17%` (`630 / 5 175`)** de los grupos (`m ≥ 2`) del corpus, concentran el **`67.1%` (`53 / 79`) de todas las sumas exactas de `Top Cords`** (**`5.5×` la tasa base**, prueba binomial exacta **`p = 6.41 × 10⁻³⁰`**; e incluso restringiendo a los grupos de esos mismos 34 quipus donde `M = 6` es `33.7%`, `p = 1.1 × 10⁻⁹`).
2. **Dos arquetipos administrativos sobre la misma plantilla estructural `M = 6 + Top Cord` (`15` quipus en `8` museos):**
   - **Arquetipo panregional estandarizado (`r = 0.85–0.99` con centroide `[6.1%, 19.4%, 10.5%, 45.7%, 8.9%, 9.5%]`):** une Santa (`QU0310`), Paracas (`QU0342`, `QU0343`), Nazca (`QU0229`), Ica (`QU0061`, `QU0410`), Lima (`QU0054`) y colecciones NMAI/AMNH (`QU0001`, `QU0002`, `QU0004`, `QU0006`, `QU0211`), donde además el **`84.9%` (`287/338`)** de las subsidiarias se concentra en las ranuras centrales `2–4` (`χ² = 178.5`, `p = 0.0002`).
   - **Segundo formato de 6 categorías con `Top Cords` (`r < 0.41` al centroide costero):** piezas de centros administrativos como **Pachacamac (`QU0106 / KH0109`, `6/8` `Top Cords` exactas sobre `M = 6`)**, **Chancay (`QU0409 / KH0424`)** y **Lima (`QU0269 / KH0277`)** reutilizan exactamente la misma arquitectura física de **6 ranuras + cuerda totalizadora superior** con pesos distintos según el rubro registrado.
3. **Control negativo de agregación horizontal (`G_resumen[j] = ∑ G_i[j]`):** al buscar grupos ordinarios de tamaño `M = 4..10` que sumen ranura por ranura otros grupos contiguos o el resto de la ficha (con la notable excepción del libro mayor `M = 8` `QU0131` ya documentado en `H-008`), en `M = 4, 5, 6, 7, 9, 10` aparecen **`0` sumas vectoriales exactas**. Es decir, los registros de `M = 6` categorías se totalizan **verticalmente por grupo mediante `Top Cords`**, no añadiendo una séptima fila resumen al final.

## Evidencia

Tabla derivada completa por ficha en [`datos/top_cords_y_sextetos_m6.csv`](./datos/top_cords_y_sextetos_m6.csv).

### Distribución por tamaño de grupo `M` en las `79` sumas exactas de `Top Cords`

| Tamaño del grupo coronado (`M`) | `2` | `4` | `5` | **`6` (6 categorías)** | `7` | `8` | `10` | `14` | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Sumas exactas `Top Cord == ∑ grupo` | 1 | 8 | 2 | **53 (67.1%)** | 3 | 9 | 1 | 2 | **79** |

### Quipus destacados con `Top Cords` exactas sobre grupos `M = 6`

| Quipu | KH | Procedencia | Museo | `Tops` exactas (`±1%`) | Exactas en `M = 6` | `r` centroide `M=6` |
| --- | --- | --- | --- | ---: | ---: | ---: |
| `QU0310` | `KH0323` | Santa | Temple Radicati (Lima) | `8 / 9` (`9`) | **8** | `0.963` |
| `QU0211` | `KH0217` | _(s.p.)_ | AMNH (Nueva York) | `8 / 12` (`11`) | **8** | `0.890` |
| `QU0342` | `KH0358` | Paracas | Världskulturmuseet (Suecia) | `7 / 17` (`14`) | **7** | `0.974` |
| `QU0106` | `KH0109` | **Pachacamac** | Museum Fünf Kontinente (Múnich) | `6 / 8` (`8`) | **6** | `-0.230` |
| `QU0054` | `KH0055` | _(s.p.)_ | MNAAHP (Lima) | `6 / 11` (`9`) | **6** | `0.966` |
| `QU0343` | `KH0359` | Paracas | Världskulturmuseet (Suecia) | `5 / 8` (`5`) | **5** | `0.992` |
| `QU0006` | `KH0007` | _(s.p.)_ | NMAI (EE. UU.) | `3 / 6` (`3`) | **3** | `0.987` |
| `QU0409` | `KH0424` | Huando, Chancay | AMNH (Nueva York) | `2 / 7` (`4`) | **2** | `0.050` (`r_H6 = 0.408`) |
| `QU0229` | `KH0235` | Nazca | Hood Museum (EE. UU.) | `1 / 1` (`1`) | **1** | `0.985` |

## Cómo reproducirlo

```bash
python3 analisis/14_ronda6_categorias_locales_arboles_y_constructivo.py
```

## Controles e incertidumbre (¿no es azar?)

- **Permutación intra-ficha (2 000 réplicas, semilla `27112026`):** permuta los valores de las cuerdas colgantes dentro de cada una de las 34 fichas conservando tamaños de grupo y valores de `Top Cords` (`79` observadas vs `23.71` esperadas, `p = 0.0005`).
- **Independencia museística y geográfica:** abarca `8` museos en Europa, EE. UU. y Perú, y al menos `6` valles/centros distintos (Santa, Chancay, Lima, Pachacamac, Paracas, Nazca).
- **Límite honesto:** la plantilla `M = 6` confirma la estandarización inca de módulos de **6 categorías locales**, pero sus pesos en la costa difieren del reparto laboral de Huánuco (`QU1001`, que no registra `Top Cords` en la reconstrucción colonial).

## Siguientes pasos / notas

- Integrar el contraste entre **protocolos multibloque sin `Top Cords`** (`QU0552`, `QU0184`, `QU1001`) y **registros tabulares de 6 categorías con `Top Cords`** (`QU0106`, `QU0310`, `QU0343`) como dos ramas complementarias de la administración inca en la presentación final.

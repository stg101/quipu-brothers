# Recursos oficiales — Corpus y material del reto

Esta carpeta reúne los **recursos oficiales** de la [Hackatón Global del Quipu 2026](https://hackatonquipu.com/#recursos): el corpus arqueológico **Open Quipu** (en sus tres ediciones), el PDF guía y el contexto del modelo etnohistórico de referencia. (Lo que el equipo produzca va en [`../equipo/`](../equipo).)

> **Importante (sección 8 de las bases).** El dataset no se redistribuye en este repositorio público: los archivos descargados viven en [`data/`](./data), que está **ignorado por git**. Para obtenerlos, ejecuta el script de descarga (abajo) o usa los enlaces directos. Los archivos de Open Quipu están bajo **licencia MIT** y se basan en el **Open Khipu Repository 2.1.0**.

## Cómo obtener el corpus

```bash
bash recursos/oficiales/descargar-corpus.sh
```

Descarga las tres ediciones y el PDF en `recursos/oficiales/data/` (y el PDF junto a este README). Fuente fijada al commit `00f56d7` del repo [`open-quipu/quipus`](https://github.com/open-quipu/quipus).

## Qué es Open Quipu

Corpus derivado del **Open Khipu Repository (OKR) 2.1.0**, pensado para buscar patrones y reconstruir la estructura de los quipus (orden, valor, color y espaciado de grupos de cada cuerda). Se ofrece en tres ediciones de alcance creciente.

> **Nota clave sobre el espaciado.** Las tres ediciones incluyen el espaciado de grupos en `group_spacing_cm`. Léelo **una vez por grupo**; un campo vacío **no equivale a cero**.

### Edición Small — buscar patrones

37 526 cuerdas de nivel 1 en una tabla sencilla, con orden, valor, color y espaciado de grupos registrado.

| Archivo | Tamaño | Descripción |
| --- | --- | --- |
| [`small/quipus.sqlite`](https://raw.githubusercontent.com/open-quipu/quipus/00f56d77fd021ead55177dd046c34340638c2609/small/quipus.sqlite) | 4.5 MB | Base SQLite |
| [`small/cords.csv`](https://raw.githubusercontent.com/open-quipu/quipus/00f56d77fd021ead55177dd046c34340638c2609/small/cords.csv) | 1.9 MB | 37 526 cuerdas |
| [`small/quipus.csv`](https://raw.githubusercontent.com/open-quipu/quipus/00f56d77fd021ead55177dd046c34340638c2609/small/quipus.csv) | 4.8 KB | 600 quipus (fichas) |

Columnas de `cords.csv`: `cord_id, quipu_id, okr_id, recorded_order, total_value, color_pattern, okr_group_id, group_spacing_cm`.

### Edición Medium — reconstruir ramas

600 fichas de inventario y 52 706 cuerdas. Incluye subsidiarias, vínculos y espaciado para reconstruir quipus.

| Archivo | Tamaño | Descripción |
| --- | --- | --- |
| [`medium/quipus.sqlite`](https://raw.githubusercontent.com/open-quipu/quipus/00f56d77fd021ead55177dd046c34340638c2609/medium/quipus.sqlite) | 8.1 MB | Base SQLite |
| [`medium/cords.csv`](https://raw.githubusercontent.com/open-quipu/quipus/00f56d77fd021ead55177dd046c34340638c2609/medium/cords.csv) | 3.8 MB | 52 706 cuerdas |
| [`medium/quipus.csv`](https://raw.githubusercontent.com/open-quipu/quipus/00f56d77fd021ead55177dd046c34340638c2609/medium/quipus.csv) | 100 KB | 600 quipus (fichas) |

### Edición Large — fuentes originales

Incluye Medium, las tablas originales del OKR y el registro KH. Úsalo para consultar medidas y contrastar fuentes.

| Archivo | Tamaño | Descripción |
| --- | --- | --- |
| [`large/quipus.sqlite`](https://raw.githubusercontent.com/open-quipu/quipus/00f56d77fd021ead55177dd046c34340638c2609/large/quipus.sqlite) | 50 MB | Base SQLite con 38 tablas (OKR + KH) |
| [`large/csv/`](https://github.com/open-quipu/quipus/tree/00f56d77fd021ead55177dd046c34340638c2609/large/csv) | ~41 MB | Las mismas 38 tablas en CSV crudo |

Tablas incluidas en la edición Large (SQLite y CSV): `accepted_color`, `accepted_knot`, `cord`, `quipu`, la familia `as1_as9_*` (Ascher), la familia `okr_*` (cuerdas, nudos, colores, clusters, registro y tablas de dominio `*_dc`), `source_manifest` y `source_record`.

## PDF guía

- **[Cómo reconstruir un quipu (PDF)](https://hackatonquipu.com/recursos/guia-reconstruir-un-quipu.pdf)** — `guia-reconstruir-un-quipu.pdf` (12 KB), incluido en esta carpeta.

## Modelo de Huánuco (QU1001) — archivos oficiales

Material oficial del **modelo etnohistórico de referencia**: la reconstrucción moderna del Quipu de Huánuco (26 cuerdas de nivel 1 + 2 subsidiarias) y la presentación de Alejo Rojas. El script los descarga en `data/modelo-huanuco/` (ignorado por git).

> ⚠️ **No se versiona** (sección 8: el modelo etnohistórico y los materiales oficiales son solo para uso durante la hackatón). Se obtienen con el script o desde los enlaces.

| Archivo | Enlace |
| --- | --- |
| Quipu Huánuco, de Alejo Rojas (PDF) | <https://hackatonquipu.com/recursos/huanuco/presentation.pdf> |
| Huánuco (SQLite) | <https://hackatonquipu.com/recursos/huanuco/quipus.sqlite> |
| Cuerdas de Huánuco (CSV) | <https://hackatonquipu.com/recursos/huanuco/cords.csv> |
| Inventario de Huánuco (CSV) | <https://hackatonquipu.com/recursos/huanuco/quipus.csv> |
| Espaciado del modelo (CSV) | <https://hackatonquipu.com/recursos/huanuco/model_group_spacing.csv> |

El `cords.csv` del modelo trae el esquema completo con subsidiarias: `cord_id, quipu_id, record_index, recorded_order, total_value, color_pattern, value_status, color_status, okr_level, parent_cord_id, okr_classification, okr_group_id, group_spacing_cm`.

## Referencias externas

Material de terceros citado en las bases (no se redistribuye aquí; solo enlaces):

| Referencia | Enlace |
| --- | --- |
| Extracto de la visita de 1549 (inglés) | <https://worldhistorycommons.org/report-general-inspection-chupaychu> |
| John V. Murra — estudio de la mit'a y las waranqas (PDF) | <https://www.chungara.cl/Vols/1983/Vol10/La_mit%27a_al_Tawaitinsuyu.pdf> |

## El modelo etnohistórico de referencia — Quipu de Huánuco

En 1549, un documento colonial registró los servicios que los chupaychos de Huánuco prestaban al Inca (cultivar, construir, tejer). El modelo (de Alejo Rojas) propone que ese registro se organizó en **dos bloques**:

| Bloque | Cálculo | Total |
| --- | --- | --- |
| Servicios estatales | (800 + 700) + 500 | **2 000** |
| Servicios locales | (800 + 580) + 500 | **1 880** |

La hipótesis espera dos bloques de 2 000, pero **la ficha no es simétrica**: el tramo local suma 580, no 700. La tarea es buscar estructuras comparables en el corpus **sin forzar los datos a coincidir**.

## Licencia y atribución

- Corpus **Open Quipu** — licencia **MIT**. Repo: <https://github.com/open-quipu/quipus>
- Basado en **Open Khipu Repository 2.1.0** — <https://doi.org/10.5281/zenodo.18025748>
- Uso dentro del reto sujeto a la **sección 8 de las [bases](../../BASES.md)**.

## Índice de enlaces oficiales

| Recurso | Enlace |
| --- | --- |
| Sección Recursos (web) | <https://hackatonquipu.com/#recursos> |
| Repo del corpus | <https://github.com/open-quipu/quipus> |
| Open Khipu Repository 2.1.0 (Zenodo) | <https://doi.org/10.5281/zenodo.18025748> |
| PDF: cómo reconstruir un quipu | <https://hackatonquipu.com/recursos/guia-reconstruir-un-quipu.pdf> |
| Bases (sección 8, apertura/licencia) | <https://hackatonquipu.com/bases> |

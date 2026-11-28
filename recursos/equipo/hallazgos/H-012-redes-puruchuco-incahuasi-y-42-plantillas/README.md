# H-012: Redes inter-quipu de consolidación (Puruchuco 3 niveles, 2.ª cadena paralela de Incahuasi `QU0502 → QU0487/QU0499`), 3 nuevos pares físicos y anatomía operativa de las 42 plantillas repetidas

| Campo | Valor |
| --- | --- |
| **ID** | `H-012` |
| **Estado** | 🟢 Validado |
| **Pregunta guía** | Nivel 1 y Nivel 3 (consolidación contable multi-quipu con control nulo inter-sitio) |
| **Autor** | Ricardo Yrupailla Meza |
| **Fecha** | 2026-11-28 |
| **Corpus / edición** | Open Quipu **Medium + Large** (Puruchuco `23` quipus, Incahuasi `29` decodificados, Pachacamac `88`/`48`, Ica `80`/`57`, Nazca `21`/`14`, Armatambo `14`/`8`; calibración nula con `4 250` pares/tríos inter-sitio emparejados por tamaño; `NULL != 0`) |
| **Script reproducible** | [`analisis/17_redes_interquipu_y_plantillas.py`](../../../../analisis/17_redes_interquipu_y_plantillas.py) |

## Resumen

Construimos un **detector ciego de redes inter-quipu de consolidación** (calibrado contra `1 000` pares globales + `2 250` pares estratificados por tamaño + `1 000` tríos nulos inter-sitio) y completamos la decodificación operativa de las **42 plantillas proporcionales repetidas** descubiertas en [`H-009`](../H-009-clustering-geografia-tasas-y-perfiles-repetidos/README.md):

1. **Control positivo — Redescubrimiento 100% ciego de los 3 niveles de Puruchuco (Urton & Brezine 2005 *Science*):**
   - **Nivel I → Nivel II (`M1b`, `p_size = 0.0040`, `p_global = 0.0010`):** `QU0287` (`UR063`, `6×16`) → `QU0292` (`UR068`, `10/14` exactas, `score = 16.84`) y `QU0288` (`UR064`, `9/14`, `score = 13.62`).
   - **Nivel II → Nivel III (`M1b`, `p_size = 0.0040`, `p_global = 0.0010`):** `QU0292` (`UR068`, `3×16`) → `QU0291` (`UR067`, **`14/14` = 100% columnas exactas**, `Σ = 3 481`, `score = 45.85 = 5.2×` el máximo nulo global `8.76`) y `QU0290` (`UR066`, **`14/14`**, `score = 42.55`), más `QU0288 → QU0291/QU0290` (`10/14`) y los espejos horizontales exactos `QU0288↔QU0292` y `QU0290↔QU0291` (`r = 1.0000`).
2. **Nuevo hallazgo — 2.ª cadena jerárquica completa de 2 niveles en Incahuasi (Unidad 20N, paralela a `QU0492`):**
   - **`QU0502` (`UR278`, UE 16, `298` L1, `37` grupos de ~9 cuerdas)** alimenta directamente a **`QU0487` (`UR266`, UE 12)** y **`QU0499` (`UR275`, UE 19)**:
     - `QU0502 → QU0487` (`M2` suma de grupo → cuerda L1): **`18/33` sumas de grupo** (`11` exactas `±0`: `3618, 1506, 1384, 2919, 2089, 1842, 1876, 2229, 4273, 2950, 1278` y `17` a `±2`), **`score = 131.21 = 2.27×`** el máximo nulo `(L,L)` (`57.84`, `p_size = 0.0040`, `p_global = 0.0010`).
     - `QU0502 → QU0499`: **`15/33` sumas de grupo** (`7` exactas `±0`, `score = 107.79`, `p_global = 0.0010`), sobre las que `QU0499` aplica luego la deducción fija **`d = 47`** (`1653 − 47 = 1606`, etc., `H-006`).
   - Esto demuestra que Unidad 20N operaba con **dos cadenas paralelas completas de libros de detalle de 9 cuerdas (`m=9`)**: (a) `QU0492 → QU0495–498 (-17 / -30)` (`H-006`) y (b) **`QU0502 → QU0487/QU0499 (-47)`**.
3. **3 nuevos pares físicos verificados forensemente** (ampliando el catálogo de `H-006` de `21` a **`24` pares reales**):
   - **Pachacamac:** **`QU0423` (`UR200`, `VA42597(B)`) ↔ `QU0424` (`UR201`, `42597 B`)** — notas de museo confirman que sus cordones primarios están **físicamente unidos en un atado textil** (`12` coincidencias distintas `>= 50`, `score = 61.01`, `p_size = 0.0040`).
   - **Ica / Ocucaje:** **`QU0161` (`VA44866C`) ↔ `QU0191` (`VA47123`)** — dos lotes de Berlín distintos donde `QU0191` abre `#1–#4` con `[1430, 670, 3424, 820]`, calcando el bloque repetido `[1430, 670, 3410, 820]` de `QU0161` (`r = 0.9969`, `p_size = 0.0040`).
   - **Callango, Ica:** **`QU0209` (`AMNH 41.2/6997`) ↔ `QU0410` (`AMNH 41.2/6996A`)** — números de acceso consecutivos compartiendo `[837, 1257, 1262, 1017, 534]` ≈ `[821, 1260, 1276, 997, 534]` (`r = 0.9991`, `MRE = 1.1%`, `p_global = 0.0010`).
4. **Anatomía operativa completa de las 42 plantillas proporcionales repetidas (`H-009`):**
   - Clasificación exacta (`|Δcoherencia| < 10⁻⁶` en `42/42`): **A. Sumación/deducción intra-grupo** (`5`: `QU0499, QU0476, QU0477, QU0488, QU0087`), **B. Matriz tabular con resumen** (`1`: `QU0131`, `8/8` columnas, color `93.8%`), **C1. Cuota fija repetida `k ≈ 1`** (`5`: `QU0571, QU0161, QU0168, QU0098, QU0138`), **C2. Escalamiento proporcional puro** (`5`, liderado por **`QU0027`** con **`CV_ratio = 0.00` y factores exactos `12 : 4 : 2 : 1`** → sumas `204, 75, 68, 34, 17`), y **D. Perfil posicional jerárquico** (`26`, incluyendo `QU0292` Nivel II de Puruchuco con color `100%` y ambos libros `m=9` de Incahuasi `QU0492` y `QU0502`). `16/42` (`38.1%`) presentan seriado cromático estricto por columna (`p_perm <= 0.01`).

## Evidencia cuantitativa

Tabla derivada completa en [`datos/redes_interquipu_y_42_plantillas.csv`](./datos/redes_interquipu_y_42_plantillas.csv).

## Límites e interpretación honesta

- **Ningún otro archivo de museo** (`Pachacamac`, `Ica`, `Nazca`, `Armatambo`) alcanza una jerarquía aditiva multi-nivel verificada equivalente a Puruchuco o Incahuasi: los cruces `M1a` brutos en Pachacamac (`65`), Ica (`99`) y Nazca (`5`) se descartan honestamente por multiplicidad sobre miles de tríos/pares (`Armatambo = 0`).
- La cadena `QU0492 → QU0496/498` (`H-006`) obtiene `p_size = 0.024–0.032` en el detector ciego `M2` por tener solo `4–5` grupos coincidentes (reportado transparentemente como límite de potencia estadística frente al umbral `0.01`, a diferencia de los `18/33` y `15/33` grupos de `QU0502`).

## Cómo reproducir

```bash
# Requiere haber ejecutado previamente analisis/09_clustering_geografia_y_tasas.py
python3 analisis/17_redes_interquipu_y_plantillas.py
```

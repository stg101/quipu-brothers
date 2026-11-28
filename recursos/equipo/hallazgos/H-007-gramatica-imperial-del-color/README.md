# H-007 — Gramática imperial del color: polaridad direccional, jerarquía de subsidiarias y acoplamiento relacional con R/V y S/Z

| Campo | Valor |
| --- | --- |
| **Estado** | 🟢 Validado |
| **Pregunta guía** | Nivel 1 / Nivel 3 |
| **Autor(es)** | Ricardo Yrupailla Meza (equipo Quipu Brothers) |
| **Fecha** | 2026-11-28 |
| **Edición del corpus** | Medium (`quipus.sqlite`) + Large (`quipus.sqlite`) — 356 quipus íntegros limpios (`39 650` cuerdas) |
| **Quipus involucrados** | Universo íntegro completo (`356` quipus; `27 327` L1 coloreadas, `9 933` L2, `1 222` L3+, `244` top-cords) |
| **Uso de IA** | Antigravity / Gemini (Google): diseño, implementación y pruebas estadísticas intra-ficha e intra-grupo (CMH, Wilcoxon, permutaciones y BH-FDR) |

> Declarado también por componente en la tabla "Declaración de uso de IA" del [README](../../../../README.md) (bases, sección 9).

## Descripción del patrón

Contrastando la hipótesis de Alejo Rojas de que el color funciona como un **sistema estructural/relacional** (y no un diccionario fijo simple), auditamos todas las cuerdas coloreadas del universo íntegro limpio (`356` quipus, `39 650` cuerdas) con controles estrictos **intra-ficha e intra-grupo** (evitando confusiones por tamaño, sitio o predominio de blanco `W`):

### Reglas cromáticas verificadas (superan todos los controles)

1. **Co-segmentación de fronteras de grupo:** un cambio de color entre cuerdas adyacentes es **`4.15×` más probable en fronteras de grupo OKR** que en el interior (`OR = 4.153 [3.81, 4.53]`, `p_Wil = 8.8 × 10⁻¹⁹`, `287` quipus).
2. **Polaridad direccional dentro de grupos OKR (`m ≥ 3`, control intra-grupo exacto):**
   - **Blanco sólido `W` ABRE los grupos:** `pos = 1` tiene **`OR = 2.755 [2.44, 3.11]`** (`p_CMH = 5.2 × 10⁻⁷¹`, `p_Wil = 0.0002`, `218` quipus) y se reduce al cierre `pos = m` (`OR = 0.734`, `p_Wil = 0.0016`). Además, intra-ficha frente a sólidos no-`W`, **`W` porta valores sistemáticamente mayores** (`mean AUC = 0.573`, `+145/−67` quipus, `p_Wil = 2.2 × 10⁻⁸`, `1.25×` mediana vs no-`W`) y menos cuerdas en blanco (`OR = 0.729`, `p = 2.7 × 10⁻¹⁰`).
   - **Compuestos `:` (*barber-pole*) y `|` (*segmentado*) CIERRAN los grupos — incluso excluyendo `W`:** frente a sólidos no-`W`, los compuestos evitan el inicio (`pos = 1`, `OR = 0.596`, `p_Wil = 0.0003`) y se concentran al cierre (`pos = m`, **`OR = 1.762 [1.55, 2.00]`**, `p_CMH = 8.6 × 10⁻²⁰`, `p_Wil = 0.0101`). Destaca **`W:KB` / `KB:W` al cierre de grupo (`OR = 2.536`, `p_CMH = 5.4 × 10⁻¹⁰`) y al cierre del quipu (`OR = 2.01`, `p_Wil = 0.0055`)** — validando a escala imperial el cierre `#26 = 500 W:KB` del Modelo Huánuco (`QU1001`) y de `QU0552`!
   - **Operador `-` (*moteado*) es estrictamente INTERIOR:** evitado en *ambos* bordes de grupo (`OR = 0.401`, `p_CMH = 2.2 × 10⁻¹²`) y en ambos extremos del quipu (`OR = 0.425`, `p = 0.0062`).
3. **Jerarquía cromática de subsidiarias (`L2` / `L3+` vs `L1`):** fuerte caída de blanco `W` (`L2 OR = 0.429`, `p = 3.9 × 10⁻¹⁴⁵`; `L3+ OR = 0.386`) y enriquecimiento masivo de marrón oscuro **`KB`** (**`OR = 4.314`** en `L2`, `p = 9.3 × 10⁻⁹⁰`; **`OR = 7.231`** en `L3+`, `p = 1.3 × 10⁻³³`).
4. **Acoplamiento relacional local `Color ↔ R/V` y `Color ↔ Nudos S/Z`:**
   - **Sin diccionario global fijo** (`W/AB/MB/KB/comp` vs `R/V` todos `p > 0.66`), **PERO altísimo acoplamiento local intra-ficha**:
     - `Color ↔ R/V` (`73` quipus mixtos): **`1.93×`** (`z = +23.64`, `p_perm = 0.0005`, `23/73` quipus con `FDR < 0.05`); **sobrevive incluso DENTRO de grupos OKR** (`235` grupos, `z = +9.18`, `p_perm = 0.0010`).
     - `Color ↔ Nudos S/Z` (`92` quipus mixtos): **`1.58×`** (`z = +15.69`, `p_perm = 0.0005`, `16/92` con `FDR < 0.05`); sobrevive estratificado por tipo de nudo (`S` simples `z = +8.06`; `L` largos `z = +7.24`) y **dentro de grupos OKR** (`z = +5.09`, `p_perm = 0.0010`).
5. **Bipolaridad de motivos cromáticos de grupo (`m = 3..8`, `2 288` grupos):** dominan **`MONOCHROME`** (`AAA…`, `37.5% vs 13.4%` nulo, `z = +55.4`) y **`RAINBOW`** (`ABC…`, `17.5% vs 12.6%`, `z = +8.8`).

### Mitos / confusiones falsadas por los controles intra-ficha
- **Top-cords `T` más compuestos:** era una **paradoja de Simpson** (crudo `42.7% vs 22.7%`, pero intra-ficha `OR = 0.903, p = 0.68`).
- **Compuestos con menores valores o más frecuentes en `L2`:** artefacto de confusión con `W` (al comparar compuesto vs sólido no-`W`: magnitud `AUC = 0.499, p = 0.65`; `L2 OR = 1.06, p_Wil = 0.99`).
- **`AAAB` como cierre suma, `AABB` como balance y `ABAB+`:** falsados (`AAAB` solo suma en `1.4%`; `AABB` balance `p = 0.15`).

## Evidencia

Tabla derivada en [`datos/reglas_gramatica_color.csv`](./datos/reglas_gramatica_color.csv).

## Cómo reproducirlo

```bash
python3 analisis/12_gramatica_del_color.py
```

## Controles e incertidumbre (¿no es azar?)

- Todas las pruebas se ejecutan estratificadas intra-ficha (Cochran-Mantel-Haenszel + Wilcoxon por quipu + permutaciones de etiquetas dentro del quipu y dentro del grupo OKR) y se corrigen por multiplicidad (BH-FDR).

## Siguientes pasos / notas

- Incorporar la polaridad `W → : / W:KB` y el acoplamiento local `Color ↔ R/V` y `Color ↔ S/Z` como panel visual central de la demo.

# H-011: Espectro Planificación Estatal vs. Ejecución Local (Benford), contraste Sierra vs. Costa, pan-imperialidad de la gramática del color y falsación forense del espejismo `Par/Impar ↔ S/Z`

| Campo | Valor |
| --- | --- |
| **ID** | `H-011` |
| **Estado** | 🟢 Validado |
| **Pregunta guía** | Nivel 1, Nivel 2 y Nivel 3 (regularidad pan-imperial vs artefacto mecánico) |
| **Autor** | Ricardo Yrupailla Meza |
| **Fecha** | 2026-11-28 |
| **Corpus / edición** | Open Quipu **Large** (`356` fichas íntegras limpias, `76 960` nudos `accepted_knot`, más `QU1001`; sin los 9 artefactos de `H-002`; `NULL != 0`) |
| **Script reproducible** | [`analisis/16_planificacion_benford_sierra_costa_nudos.py`](../../../../analisis/16_planificacion_benford_sierra_costa_nudos.py) |

## Resumen

Evaluamos cuantitativamente dos tesis centrales de [`presentacion-resumen.md`](../../../oficiales/presentacion-resumen.md) (§4.4 museos de Lima e Ica = ejecución local; §2.7 contraste Sierra vs. Costa) junto con la microestructura de nudos en `okr_knot`:

1. **Caracterización exploratoria de §4.4 (índice de redondez/repetición y Benford; no clasificación histórica validada):**
   - `QU1001` (`I_plan = 0.889`, `m10 = 96.2%`, `m20 = 88.5%`, Benford `p = 0.0005`) ocupa el **percentil `99.6`** del corpus (solo superado por el inventario plano `QU0442`, `0.932`).
   - Sobre `282` fichas con `>= 15` positivos, **`15.2%` (`43/282`)** recibe la etiqueta operativa «Planificación Fuerte» del índice; el **`69.9%` (`197/282`)** y el **`71.4%` (`90/126`)** de los 6 sitios foco de Lima e Ica (`Pachacamac, Puruchuco, Armatambo, Ica, Nazca, Incahuasi`) no alcanzan los umbrales de planificación del índice (`40–41%` no rechazan Benford Monte Carlo a `p >= 0.05`). Estas etiquetas derivan de las reglas del índice, no de funciones históricas observadas.
   - Posición de referentes: **`QU0184`** (`#12/282`, `m10 = 96.2%` idéntico a `QU1001`), **`QU0051`** (`#14/282`, `m10 = 88.9%`) y **`QU0552`** (`#36/282`, híbrido `m20 = 38.5%`, `q = 0.0004`) se ubican en la franja de planificación, mientras **`QU0131`** (`#215`, libro mayor Ica) y **`QU0242`** (`#231`, Leymebamba, `p_Benf = 0.928`) son ejecución orgánica.
2. **Contraste binario Sierra (`20`, Leymebamba `UR`) vs. Costa (`210` total, `119` `UR`) y pan-imperialidad de `H-007`:**
   - Controlando catalogador (`UR`) + BH-FDR, la **bipartición `R/V` intra-quipu** separa abruptamente Sierra (**`95.0%`**, `19/20`, mezcla med `0.360`) de Costa (**`21.8%`**, `26/119`, med `0.000`; `q_MW = 5.8×10⁻¹⁰`, `q_perm = 0.0050`), y Sierra exhibe **3.3× mayor `L2/L1`** (`0.372` vs `0.114`, `q = 0.0066`), más grupos (`13.5` vs `7.0`, `q = 0.0256`) y más `L3+` (`55.0%` vs `26.4%`, `q = 0.0333`). No hay más cierres duales `500/500` en Sierra (`0/20`; `13/20` cierran con un último grupo sin nudos).
   - **Separación de la gramática del color (`H-007`) en Pan-Imperial vs. Costeña:**
     - **Pan-imperiales (fuertes en Costa Y Sierra):** `:` barber-pole al cierre de grupo (`Costa OR = 1.99`, `Sierra OR = 2.40`, `p_het = 0.305`, sin `W` Sierra `OR = 4.24`), giro a `KB` y caída de `W` en `L2/L3+` (`KB`: Costa `6.99×`, Sierra `1.97×`; `W`: Costa `0.26×`, Sierra `0.57×`), y acoplamiento **`Color ↔ R/V`** (`Costa z = +18.7`, `Sierra z = +13.8`, `p = 0.0005` activo en Pachacamac, Ica, Leymebamba e Incahuasi).
     - **Costeñas (no replican en Leymebamba):** `W` abriendo grupos (`Costa OR = 3.64` vs `Sierra OR = 1.24, p = 0.36`, `p_het = 1.8×10⁻⁵`), `-` interior (`Costa OR = 0.33` vs `Sierra 1.39, p = 0.61`) y `Color ↔ S/Z` (`Costa z = +13.4` vs `Sierra z = -0.26, p = 0.58`).
3. **Asimetría mecánica `L` vs `S` (`16.13×`) y falsación forense del espejismo `Par/Impar ↔ S/Z`:**
   - En cuerdas con nudos `L (2..9)` y `S` (órdenes superiores) (`N = 7 080`), **`L=S → S=Z` (`1 419`) supera `16.13×`** (**`47.59×`** en Costa!) a `L=Z → S=S` (`88`, McNemar `p = 9.1×10⁻³¹⁰`), mientras `E (1)` vs `S` es completamente nulo (`OR = 0.92, p = 0.365`).
   - El test ingenuo `Par/Impar ↔ S/Z` (*Hanan/Hurin*) arroja un aparente **`z = +55.80`** (`27/98` quipus `FDR < 0.05`), pero **al controlar por tipo de nudo desaparece al 100%** (solo nudo `L`: `OR = 1.032, p_CMH = 0.804, 0/34` quipus; solo nudo `S`: `OR = 1.055, 0/22` quipus): era íntegramente un artefacto mecánico de la asimetría `L` vs `S` (múltiplos de 10 carecen de nudo `L`; terminados en `1` usan nudo `E`). Tampoco existe regla de paridad en `R/V` (`OR = 1.017, p = 0.818`) ni en `Color W vs Oscuro` (`OR = 0.948, p = 0.410`).

## Evidencia cuantitativa

Tabla derivada completa en [`datos/espectro_benford_sierra_costa_nudos.csv`](./datos/espectro_benford_sierra_costa_nudos.csv).

## Límites e interpretación honesta

- **Corrección de alcance tras revisar `Algoritmo Detalle.md`:** los porcentajes anteriores no validan que esas piezas sean registros de ejecución, ni contrastan la cifra de «98%» mencionada en la exposición. No hay etiquetas independientes de función para calibrar sensibilidad/especificidad. No rechazar Benford tampoco prueba ejecución local: el índice describe regularidades numéricas, compatibles con varias funciones. `QU0442`, inventario repetitivo, ilustra por qué redondez alta no identifica por sí sola planificación laboral.

- Toda la muestra limpia de **Sierra (`N = 20`)** proviene de Leymebamba/Chachapoyas (el único registro explícito de Cuzco, `QU0362`, tiene `36.4%` de cuerdas rotas y queda excluido del universo limpio), por lo que no se puede separar una convención Chachapoya de una regla pan-serrana sin más archivos de Sierra.
- `100%` de los `128` nudos `TF` en `Large` se concentran en `QU0434`, ya excluido en `H-002` (`0` en el universo limpio).

## Cómo reproducir

```bash
python3 analisis/16_planificacion_benford_sierra_costa_nudos.py
```

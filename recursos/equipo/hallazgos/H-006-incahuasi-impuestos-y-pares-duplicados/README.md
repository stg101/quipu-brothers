# H-006 — Impuestos de cuantía fija en Incahuasi (Cañete), contabilidad en 2 niveles y 21 pares duplicados ("Checks and Balances")

| Campo | Valor |
| --- | --- |
| **Estado** | 🟢 Validado |
| **Pregunta guía** | Nivel 1 / Nivel 3 |
| **Autor(es)** | Ricardo Yrupailla Meza (equipo Quipu Brothers) |
| **Fecha** | 2026-11-28 |
| **Edición del corpus** | Medium (`quipus.sqlite`) + Large (`quipus.sqlite`, incluyendo 23 piezas de Incahuasi solo en `Large`) |
| **Quipus involucrados** | Incahuasi: `QU0488`, `QU0489`, `QU0476`, `QU0477`, `QU0491`, `QU0499`, `QU0487`, `QU0490`, `QU0492`, `QU0495`–`QU0498`, `JC001`–`JC023`; pares verificados: 21 pares físicos distintos (incluyendo tríada `QU0048`↔`QU0346`↔`QU0223`, `QU0094`↔`QU0571`, `QU0187`↔`QU0455`); duplicados de catálogo excluidos: `QU0137`↔`QU0468` y `QU0118`↔`QU0458` |
| **Uso de IA** | Claude Code (Anthropic) y Antigravity / Gemini (Google): barrido con nulos permutacionales de restas `a − b = c`, auditoría completa de Incahuasi en `Medium + Large`, reconstrucción en 2 niveles de `QU0492` y detección global de pares duplicados con control intra-sitio vs inter-sitio |

> Declarado también por componente en la tabla "Declaración de uso de IA" del [README](../../../../README.md) (bases, sección 9). Referencias bibliográficas: Urton & Chu (2015, 2019, *"The Invention of Taxation in the Inka Empire"*), Urton & Brezine (2005, Puruchuco), Ascher & Ascher (1981).

## Descripción del patrón

Más allá de buscar copias del modelo de Huánuco, auditamos operaciones aritméticas de control fiscal y doble contabilidad en todo el corpus íntegro (`Medium + Large`):

1. **Deducción fiscal fija (`a − d = c`, `d ≥ 5`) — firma estadística exclusiva de Incahuasi (Cañete):**
   - En las 587 fichas L1, **`6/29` (`20.7%`) de Incahuasi** frente a **`0/558` (`0.0%`) en todo el resto del corpus** presentan `≥ 4` tripletas exactas no solapadas de sustracción constante (**test exacto de Fisher `p = 8.58 × 10⁻⁹`**; bajo nulo permutacional intra-ficha de 500 permutaciones con `a ≥ 20`: `5/7` fichas significativas del corpus son de Incahuasi, todas con `p = 0.002`).
   - Cuotas fijas verificadas: **`d = 15`** en `QU0488` (`16` tripletas: `106−15=91`, `206−15=191`, `238−15=223`…) y `QU0476` (`10`); **`d = 10`** en `QU0489` (`13`: `613−10=603`, `328−10=318`…) y `QU0477` (`8`); **`d = 46/47`** en la tríada del maní `QU0491` (`9` con `46`), `QU0499` (`7` con `47`: `1653−47=1606`, `2247−47=2200`…) y `QU0487` (`3` con `47`); **`d = 208`** en `QU0490`; **`d = 30`** en `QU0497`; **`d = 17`** en `QU0498`.
   - Adicionalmente, `large/quipus.sqlite` contiene **`23` especímenes extra de Incahuasi (`JC001`–`JC023` / `KH0608`–`KH0630`, campaña 2016 Sector B)** con nudos registrados en `okr_knot` pero sin `quipu_id` en `Medium` (`TOTAL_VALUE = NULL`).

2. **Agregación jerárquica en 2 niveles descifrada en `QU0492` (*Quipu del Maní*, Unidad 20N de Incahuasi):**
   - Los **totales de grupo L1** de `QU0492` (`1200, 1332, 1402, 1300, 1575, 1256`) reaparecen **exactos (`±0`)** en `QU0496` (`UR273B`) y `QU0498` (`UR274B`), donde `QU0498` descuenta **`17`** (`1332→1315`, `1402→1385`, `1300→1283`).
   - Simultáneamente, los **totales de subsidiarias L2** de esos mismos grupos de `QU0492` (`453, 450, 608, 593, 673`) reaparecen (`±2`) en los quipus físicamente atados `QU0495` (`UR273A`) y `QU0497` (`UR274A`), donde `QU0497` intercala la deducción **`30`**.

3. **21 pares físicos reales de doble contabilidad ("Checks and Balances") + higiene de catálogo OKR:**
   - **2 duplicados de catálogo en Berlín detectados y excluidos:** `QU0137` ↔ `QU0468` (documentado en `okr_registry.comments`) y **`QU0118` (`AS107 / VA24370(B)`) ↔ `QU0458` (`UR237 / VA 66834`) — duplicado NO documentado en OKR**, invertido (`R`), con coincidencia al centímetro en las 29 cuerdas.
   - Excluyendo esos 2 duplicados, la tasa de pares casi idénticos (`A1-estricto`: `L ≥ 8, r ≥ 0.99, MRE ≤ 3%`) es **`13.86×` mayor dentro del mismo sitio que entre sitios distintos** (`6/7 561` vs `2/34 924`, Fisher `p = 6.39 × 10⁻⁴`, `10 000` permutaciones `p = 0.0008`; criterio `A1-específico`: `RR = 7.70×`, `p_perm = 0.0002`).
   - **21 pares de especímenes físicos distintos** verificados por `MUSEUM_NUM`, institución y medidas: Incahuasi (7), Puruchuco/Huaquerones (3), Ica/Pisco (3), Pachacamac (1), Leymebamba (1) y **6 pares transcontinentales** que reúnen archivos antiguos hoy dispersos en distintos museos:
     - **Tríada Costa Sur en 3 continentes:** `QU0048` (MNAAHP Lima) ↔ `QU0346` (Gotemburgo, Suecia: **`L = 31`, `r = 0.9995`, `MRE = 0.00%`, `12` exactos de 4 dígitos**) ↔ `QU0223` (Royal Ontario Museum, Toronto).
     - **Par París–Lima:** `QU0094` (Quai Branly) ↔ `QU0571` (MNAAHP Lima: `L = 22`, `r = 0.9982`, `9` exactos).
     - **Par Pachacamac–Huacho (Berlín):** `QU0187` ↔ `QU0455` (**`L = 80`, `r = 0.9972`, `MRE = 0.00%`, `24` exactos, `7` sumas de grupo**).

## Evidencia

Tabla derivada en [`datos/incahuasi_deducciones_y_pares.csv`](./datos/incahuasi_deducciones_y_pares.csv).

## Cómo reproducirlo

```bash
python3 analisis/10_contabilidad_restas_balances_periodos.py
python3 analisis/11_incahuasi_y_pares_duplicados.py
```

## Controles e incertidumbre (¿no es azar?)

- Las restas exigen `a ≥ 20` y pasan control permutacional intra-ficha (`500` permutaciones, `p = 0.002`) y test exacto de Fisher geográfico (`p = 8.58 × 10⁻⁹`).
- La detección de pares excluye explícitamente tallies planos (`1`, `10`, `60`), verifica `MUSEUM_NUM`/institución/`pc_len`/`n_l1` en `large/quipus.sqlite` para separar duplicados de catálogo de copias administrativas reales, y se calibra mediante `10 000` permutaciones de sitio (`p = 0.0002–0.0008`).
- *Alerta de catalogación en Incahuasi:* `UR` (Sectores A/C) registra `100% TWIST = S`, mientras `JC` (Sector B) registra `99.9% Z` incluso con `pc_twist = S` (posible diferencia de convención *spin* vs. *ply* entre catalogadores).

## Siguientes pasos / notas

- Integrar el visor de pares transcontinentales (`QU0048`–`QU0346`–`QU0223`, `QU0187`–`QU0455`) y las deducciones de Incahuasi (`QU0488`, `QU0492`, `QU0499`) en la demo interactiva.

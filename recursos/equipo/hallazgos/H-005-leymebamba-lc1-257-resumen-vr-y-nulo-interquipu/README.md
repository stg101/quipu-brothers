# H-005 — Archivo provincial de Leymebamba (LC1-257): convenio interno V → R en QU0244 y control nulo inter-quipu

| Campo | Valor |
| --- | --- |
| **Estado** | 🟢 Validado *(convenio interno `V→R` en `QU0244` y contraste de Sierra validados; vínculo contable inter-quipu descartado tras FWER66)* |
| **Pregunta guía** | Nivel 1 / Nivel 2 / Nivel 3 |
| **Autor(es)** | Ricardo Yrupailla Meza (equipo Quipu Brothers) |
| **Fecha** | 2026-11-28 |
| **Edición del corpus** | Medium (`quipus.sqlite`) + Large (`quipus.sqlite`) |
| **Quipus involucrados** | Lote `CMA-628 / LC1-257`: `QU0240` (`257A`), `QU0231` (`257B`), `QU0241` (`257C`), `QU0242` (`257D`), `QU0243` (`257E`), `QU0244` (`257F`); lote contrastado `LC1-109` (8 piezas) |
| **Uso de IA** | Claude Code (Anthropic), Codex (OpenAI) y Antigravity / Gemini (Google): autopsia física/estructural de `LC1-257` en `Large`, identificación del resumen interno `V→R` en `QU0244`, y nulo empírico inter-quipu (1 000 lotes externos) |

> Declarado también por componente en la tabla "Declaración de uso de IA" del [README](../../../../README.md) (bases, sección 9).

## Descripción del patrón

Al auditar el archivo provincial de **Laguna de los Cóndores (Leymebamba, Chachapoyas — Sierra Norte)** en `large/quipus.sqlite` —motivado por la presencia constante de `QU0242` (`UR013`, `18/18` en sensibilidad en [`H-003`](../H-003-qu0552-y-top5-genero-planificacion/README.md)) y su vínculo físico documentado con `QU0241` y `QU0244`— se establecen tres conclusiones claras y verificables:

1. **El eje constructivo de `LC1-257` es el anclaje `R`/`V` (recto/verso), no la dirección de nudos `S`/`Z`:**
   - En las piezas auditadas, los nudos son casi uniformemente `S` (`QU0231` tiene `68 S` consecutivos), mientras el anclaje `ATTACHMENT` (`R`/`V`) estructura los bloques con limpieza notable: `QU0242 = 7R | 14V | 1R` y `QU0244 = 6R | 45V | 11R`.
   - En las 6 piezas de `LC1-257`, **0 cuerdas** con `≥ 2` subsidiarias cumplen `Σhijos == padre`: las subsidiarias L2/L3 actúan como sub-categorías o ajustes de detalle (distinto al mecanismo de cuerda-suma `MB` descifrado en `QU0184`, [`H-004`](../H-004-desciframiento-interno-y-variables-constructivas-large/README.md)).

2. **Segundo desciframiento contable interno confirmado — `QU0244` (`LC1-257F`, convenio `V detalle → R resumen`):**
   - Dentro de la tripartición `6R | 45V | 11R` de `QU0244` (`n=65`, suma L1 observada `27 438`), los bloques `V` centrales registran el detalle itemizado y el bloque final `11R` (`G9` + `G10`) concentra los totales de resumen con coincidencias directas:
     - **`G6` (`V`, `#40–#43`, 4 cuerdas) = `2 018`** ⟶ **`#57` (`R`, en `G9`) = `2 018` exacto**.
     - **`G8` (`V`, `#52–#53`, 2 cuerdas) = `220`** ⟶ **`#60` (`R`, en `G9`) = `220` exacto**.
     - **`G7` (`V`, `#44–#51`, 8 cuerdas) = `2 761`** ⟶ **`#58 + #59` (`R`, en `G9`) = `1 473 + 1 290 = 2 763`** (`99.93%`).

3. **Control nulo inter-quipu (1 000 lotes externos, FWER sobre 66 pruebas) — resultado negativo honesto:**
   - **Ninguna relación contable inter-quipu supera FWER66** ni en `LC1-257` (6 piezas), ni en el trío físicamente atado `C/D/F`, ni en `LC1-109` (8 piezas):
     - Sumas estructurales exactas en `LC1-257`: `14` obs vs `8.31` esperadas (`p = 0.168`, `FWER66 = 0.991`).
     - Trío atado `C/D/F`: `1` suma estructural exacta vs `1.16` esperadas (`p = 0.491`, `FWER66 = 1.000`).
     - La coincidencia exploratoria `QU0241` (subtotal L1 parcial `2 019`, 11 valores NULL) ↔ `QU0244` (`G6 = 2 018`) —y `QU0242` (`L1+L2 = 630`) ↔ `QU0244` (`#40 = 630`)— arroja `p exploratorio = 0.020`, pero **`FWER66 = 0.435`**, por lo que queda documentada únicamente como hipótesis para inspección física y **no** como vínculo contable validado.
   - Lo único sugerente a nivel de lote es la similitud en **histogramas de tamaños de grupo** dentro de `C/D/F` (`cos = 0.765` vs `0.198` nulo, `p = 0.002`, `FWER66 = 0.054`), compatible con estilo de taller/archivo compartido.
   - Ninguna pieza replica el perfil `H6` de Huánuco (`QU0240` ajusta mejor a una plantilla monótona `0.988` que a `H6 = 0.951`, coherente con [`H-001`](../H-001-jerarquia-magnitudes-y-controles-nulos/README.md)).

## Evidencia

Tabla derivada en [`datos/resumen_lc1_257.csv`](./datos/resumen_lc1_257.csv).

| Pieza `LC1-257` | Quipu (Alias) | `n_l1` (conocidos) | Grupos | Suma L1 obs. | Eje `R`/`V` | Rol observado en el dossier |
| --- | --- | ---: | ---: | ---: | --- | --- |
| `257A` | `QU0240` (`UR011`) | 176 (132) | 24 | 235 373 | Mixto por grandes bloques | Sumario mayor; `cos_monotono = 0.988` > `H6 = 0.951` |
| `257B` | `QU0231` (`UR002`) | 72 (69) | 10 | 34 756 | Mixto (`68 S` nudos) | Grandes agregados (`G4 = 20 312`, par `8 817 / 8 661`) |
| `257C` *(atado)* | `QU0241` (`UR012`) | 50 (39) | 12 | 2 019 | Mixto (`2V \| 10R \| ...`) | `G1 = 1 176` (58%); `54` L2 + `22` L3+ (ajuste/detalle) |
| `257D` *(nexo)* | `QU0242` (`UR013`) | 24 (16) | 7 | 451 | **`7R \| 14V \| 1R`** | Nudo que ata `C-D-F`; detalle fino (`27/31` L2 `≤ 5`) |
| `257E` | `QU0243` (`UR014`) | 23 (13) | 10 | 224 | `9R \| ... \| 4V` | Registro menor de detalle |
| `257F` *(atado)* | `QU0244` (`UR015`) | 65 (56) | 11 | 27 438 | **`6R \| 45V \| 11R`** | **Convenio `V→R` confirmado:** `#57=2018=G6`, `#60=220=G8`, `#58+#59=2763≈G7(2761)` |

## Cómo reproducirlo

```bash
python3 analisis/07_leymebamba_nulo_interquipu.py
python3 analisis/08_leymebamba_autopsia_rv.py
```

## Controles e incertidumbre (¿no es azar?)

- El nulo empírico muestrea `1 000` lotes externos (fuera de Leymebamba/Chachapoyas/LC1, excluyendo los artefactos de `H-002`) emparejando cada pieza por `n_l1` y cobertura de valores, y corrige `FWER` conjuntamente sobre `66` métricas (`22 × 3` lotes).
- Los valores de `QU0231`, `QU0240`, `QU0241` y `QU0244` incluyen notas de ajuste de posiciones por Carrie Brezine y Gary Urton (2004), documentadas en `okr_khipu_main.NOTES`.
- **Aporte estratégico:** `LC1-257` actúa como **caso de contraste de Sierra** que valida que la lectura constructiva en `Large` descubre convenios administrativos reales (`V→R` en `QU0244`), a la vez que delimita dónde termina el género específico del modelo de Huánuco (`QU0552` y `QU0184`).

## Siguientes pasos / notas

- Integrar el contraste `QU0552` (planificación `S→Z` + tercios) vs. `QU0184` (cuerda-suma `MB`) vs. `QU0244` (resumen `V→R` de Sierra) como eje comparativo en la demo y presentación final.

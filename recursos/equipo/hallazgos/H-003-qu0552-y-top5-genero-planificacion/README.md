# H-003 — Autopsia forense de QU0552 (PE037) y Top 5 preliminar del género de planificación estatal

| Campo | Valor |
| --- | --- |
| **Estado** | 🔵 En validación |
| **Pregunta guía** | Nivel 1 / Nivel 2 |
| **Autor(es)** | Ricardo Yrupailla Meza (equipo Quipu Brothers) |
| **Fecha** | 2026-11-28 |
| **Edición del corpus** | Medium (`quipus.sqlite`) + Large (`quipus.sqlite`) + Modelo Huánuco (`QU1001`) |
| **Quipus involucrados** | `QU0552` (`PE037`), `QU0184` (`AS172`), `QU0442` (`UR219`), `QU0051` (`AS041`), `QU0032` (`AS031`) — además contrastados: `QU0223`, `QU0171`, `QU0452` |
| **Uso de IA** | Claude Code (Anthropic), Antigravity (Google) y Codex (OpenAI): detector aritmético con p-valor binomial, auditoría forense en `large/quipus.sqlite` y contraste contra controles nulos |

> Declarado también por componente en la tabla "Declaración de uso de IA" del [README](../../../../README.md) (bases, sección 9).

## Descripción del patrón

Dentro de los **208 `protocolo_multibloque`** aislados en [`H-002`](../H-002-taxonomia-y-auditoria-medium-vs-large/README.md) y tras descartar los artefactos de rotura/codificación de `large/quipus.sqlite`, un núcleo muy reducido exhibe la combinación estructural y aritmética del **género de planificación/reparto administrativo** representado por el Quipu de Huánuco (`QU1001`): aritmética limpia de cuotas (múltiplos de unidad base o particiones exactas), bipartición física en dos grandes secciones, sub-bloques ordenados y subsidiarias pequeñas de ajuste.

### Candidato #1 indiscutible del corpus: `QU0552` (`PE037` / `KH0567`, Costa Central — Huacho)

Metadatos arqueológicos (`large/quipus.sqlite`): `INVESTIGATOR_NUM = HP037` (colección Hugo Pereyra), `MUSEUM_NUM = MNAAHP 4202`, `PROVENANCE = Costa Central, Huacho`, `NOTES = "1. Expedition Dr. Tello, 1932"`, cordón primario `64.0 cm` en algodón (`CN`), **96% intacto**.

Evidencias independientes convergentes (Medium + Large):

1. **Escala idéntica al modelo:** exactamente **26 cuerdas de nivel 1** (como `QU1001`) + **6 subsidiarias de nivel 2** (`90, 40, 50, 50, 20, 10`).
2. **Aritmética de reparto única en los 587 quipus (`1 de 587`, `p = 1.0e-12` vs tasa base empírica 34.6%):**
   - **16/16** valores no múltiplos de 10 son **tercios exactos** de `100/3` y `400/3` (`133/134`, `266/267`, `666/667`, `1334`, `1434`, con `#20–#22 = 666 + 667 + 667 = 2 000` exacto y `G5 = 133 + 267 = 400` exacto). Ningún otro quipu del corpus supera 2 tercios.
   - **10/10** valores restantes son múltiplos de `20` (incluyendo **`G4 = [40, 40, 40, 40] = 160`**, la unidad base canónica de Huánuco).
   - Exceso de pares/corridas simétricas `+29 pp` sobre permutación aleatoria interna.
3. **Doble bipartición física independiente (solo verificable al cruzar con `large`):**
   - **Vacío de `9.3 cm` en `G6`** (`9.7 → 19.0 cm`, frente a `0.3–1.8 cm` en el resto) dividiendo **6 grupos (`#1–#16`, suma `4 586` = 49.2%)** vs **10 cuerdas (`#17–#26`, suma `4 733` = 50.8%)**.
   - **Transición única y limpia de dirección de nudos `S → Z`** (`#1–#17` 100% nudos `S` con centenas a `2.5–4.0 cm` vs `#18–#26` 100% nudos `Z` con centenas desplazadas a `5.5–7.0 cm` y unidades a `16.5–17.5 cm`). Solo **6 de 587** quipus en todo el corpus tienen una bipartición limpia `S ↔ Z`, y **`QU0552` es el único con aritmética limpia**.
4. **Reconstrucción forense del cierre `#23–#26`:** de las 32 cuerdas totales (26 L1 + 6 L2), **29 están intactas (`18–61 cm`)** y las **únicas 3 cuerdas rotas (`TERMINATION = 'B'`) están cortadas exactamente a `8.0 cm`** (`#25 = 300`, `sub #25 = 20`, `sub #26 = 10`). Como el clúster de 5 nudos simples (`500` y `50`) arranca a `6.5–7.0 cm`, la fractura a `8.0 cm` truncó los nudos inferiores: el cuarteto original intacto era casi con certeza **`4 × (500 + 50 sub = 10% exacto) = 2 000 (+ 200 subs)`**, cerrando en **`#26 = 500 (W:KB)`** (mismo color compuesto de cierre que `#26` de Huánuco) y con apertura cromática **`W → MB`** en sus 4 grandes bloques (`#1–2`, `#5–6`, `#17–18`, `#23–24`).

### Límites honestos de `QU0552` (sin forzar los datos)
- Su similitud coseno de los 6 grupos pre-salto `[1867, 1474, 153, 160, 400, 532]` contra `H6` es `0.902` (no valida la proporción exacta `H6` de Huánuco).
- Todavía no existe prueba semántica que mapee cada uno de sus 6 grupos a los 6 oficios locales específicos de Huánuco.

## Evidencia — Top 5 preliminar verificado en `Large` (Pregunta 2)

Matriz completa de los 8 mejores protocolos genuinos en [`datos/top8_protocolos_vs_huanuco.csv`](./datos/top8_protocolos_vs_huanuco.csv).

| # | Quipu (Alias) | Procedencia / Integridad | Evidencia verificada (`Medium` + `Large`) | Límites / objeciones |
| --- | --- | --- | --- | --- |
| **1** | **`QU0552`** (`PE037`) | Costa Central, Huacho · **96% intacto** | 26 cuerdas, 100% tercios+`m20` (`p=1e-12`, único 1/587), gap `9.3 cm` (`6 grps \| 10 crds`, `49/51%`), bipartición `S→Z` + salto vertical, `5/6` subs ajuste, cierre reconstruible `4×(500+50)` con `#26 W:KB`. | Sin mapeo semántico probado de las 6 categorías; `cos(H6)=0.902`. |
| **2** | **`QU0184`** (`AS172`) | Pachacamac · **97% intacto** | `n=32`, gap real `32.0 cm`, bloque principal `100% m10` y `85% u=20` (`p=5.2e-11`), pares simétricos (`1000/1000`, `620/620`, `500/500`, `200/200`), `3/23` subs ajuste en cola + 16 subs `MB` paralelas (`23 192` vs cabecera `23 500`). | Escala muy alta (`14 430` / `23 500`); género híbrido entre planificación y registro paralelo. |
| **3** | **`QU0442`** (`UR219`) | Ica · **92% intacto** | `n=65`, `100% m10` y `u=60` (66%) **verificados por alturas verticales de nudos en `large`** (`p=1.8e-27`), gap real `18.5 cm`, 4 bloques (cabecera `930` + cuerpo de cuotas `60/100` + cierre `500`). | Sin subsidiarias (`0/0`); cuerpo muy homogéneo (cuotas repetitivas). |
| **4** | **`QU0051`** (`AS041`) | MNAAHP Lima · **97% intacto** | `n=32`, gap real `6.0 cm` (`46.4% \| 53.6%`), `u=5` (60%) / `m10=53%`, `5/18` subs ajuste (`30/460`, `20/70`), 6 colores presentes. | Semi-seriación leve (`LD` abre 9 de 10 grupos). |
| **5** | **`QU0032`** (`AS031`) | Peabody Harvard · **82% intacto** | `n=54`, gap real `15.0 cm` (`40% \| 60%`) dividiendo `3 \| 6` grupos, **bipartición `Z→S` única**, suma total `2 020`, `3/19` subs ajuste. *(Alternativas empíricas: `QU0223` o `QU0452`.)* | Valores empíricos (`m10=24%`), no cuotas decimales puras. |

## Cómo reproducirlo

```bash
python3 analisis/02_detector_planificacion.py
python3 analisis/03_taxonomia_y_auditoria_large.py
```

## Controles e incertidumbre (¿no es azar?)

- La tasa base empírica de cuotas (múltiplo de 10 o tercio) sobre los `14 965` valores `≥ 10` de Medium es **34.6%** (`31.1%` múltiplos de 10; `3.47%` residuos de tercio). Sobre esa tasa base, `QU0552` obtiene `p = 1.0e-12` (y es el único espécimen de 587 con 16 tercios exactos).
- Todos los candidatos del Top 5 pasaron la auditoría física de `large/quipus.sqlite` (`≤ 18%` cuerdas rotas, sin notas de lectura inválida ni desplazamiento ×10).
- **Pendiente para Ronda 3 (para pasar de 🔵 En validación a 🟢 Validado):** construir un **nulo conjunto multidimensional** para el puntaje de género planificación (p-valor global de la combinación aritmética + bipartición física + `S↔Z` + subsidiarias) e investigar en profundidad la estructura interna de los 6 grupos de `QU0552` y los otros 5 quipus con bipartición `S↔Z`.

## Siguientes pasos / notas

- Explorar en Ronda 3 si `QU0552`, `QU0184` y los demás quipus `S↔Z` comparten convenciones constructivas o cromáticas adicionales en `large/quipus.sqlite` (p. ej. torsión de cuerdas, fibra, anclajes `R`/`V`).

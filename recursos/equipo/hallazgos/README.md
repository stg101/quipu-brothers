# Hallazgos

Registro de los patrones que el equipo va encontrando en el corpus. El objetivo es que cada hallazgo quede **documentado, con evidencia y reproducible** — tal como lo evalúa el jurado (bases, secciones 8, 9 y 13).

## Cómo registrar un hallazgo

1. Copia [`PLANTILLA.md`](./PLANTILLA.md) a una carpeta nueva `H-00X-nombre-corto/README.md`.
   - El ID es correlativo: `H-001`, `H-002`, … El `nombre-corto` es un slug descriptivo (ej. `H-003-bloques-de-2000`).
2. Rellena la plantilla. Guarda la evidencia derivada en `datos/` y los gráficos en `figuras/`.
3. Agrega una fila a la tabla **Índice** de abajo.
4. Commit con tu propia identidad.

```
H-00X-nombre-corto/
├── README.md     # el hallazgo
├── datos/        # CSV pequeños de evidencia (el corpus NO se copia aquí)
└── figuras/      # gráficos o capturas
```

## Estados

| Estado | Significado |
| --- | --- |
| 🟡 Candidato | Patrón detectado, aún sin validar. |
| 🔵 En validación | Se están aplicando controles para descartar el azar. |
| 🟠 No concluyente | La evaluación disponible no distingue suficientemente las hipótesis; se conserva la evidencia y sus límites. |
| 🟢 Validado | Supera los controles; hay evidencia sólida. |
| ⚪ Descartado | Se revisó y no se sostiene (se deja registrado igual). |

Una p ajustada mayor que 0,05 no basta para marcar «descartado». Hay que distinguir datos inválidos, incompatibilidad con un detector particular y falta de evidencia estadística. El [análisis de controles](../notas/auditoria-de-checks-y-grados-de-evidencia.md) documenta esta distinción. Los ajustes de FDR corresponden a conjuntos de contrastes, no a probabilidades de falsedad de cada quipu.

## Reglas

- **No copiar el corpus oficial aquí.** En `datos/` solo van tablas *derivadas* y pequeñas que produzca el equipo, documentando de qué edición/consulta salieron. El dataset original vive en `recursos/oficiales/data/` (ignorado por git).
- **Reproducibilidad:** cada hallazgo debe decir exactamente cómo reproducirlo (consulta SQL o script, y sobre qué edición del corpus).
- **No forzar los datos a coincidir** con el modelo. Un hallazgo que no se sostiene también se registra como ⚪ Descartado.

## Índice de hallazgos

| ID | Título | Pregunta guía | Quipus | Estado | Autor |
| --- | --- | --- | --- | --- | --- |
| [`H-001`](./H-001-jerarquia-magnitudes-y-controles-nulos/README.md) | Ordenamiento jerárquico de magnitudes en grupos OKR y límites estadísticos de la firma H6 | Nivel 1 / 3 | Corpus Medium (587 fichas) | 🟢 Validado | Ricardo Yrupailla Meza |
| [`H-002`](./H-002-taxonomia-y-auditoria-medium-vs-large/README.md) | Taxonomía estructural del corpus y auditoría forense anti-artefactos (Medium vs Large) | Nivel 1 / 3 | 587 fichas (9 artefactos expuestos) | 🟢 Validado | Ricardo Yrupailla Meza |
| [`H-003`](./H-003-qu0552-y-top5-genero-planificacion/README.md) | Autopsia forense de QU0552 (PE037), nulo multidimensional y Top 5 consolidado del género de planificación | Nivel 1 / 2 / 3 | `QU0552`, `QU0184`, `QU0242`, `QU0051`, `QU0032` | 🔵 En validación | Ricardo Yrupailla Meza |
| [`H-004`](./H-004-desciframiento-interno-y-variables-constructivas-large/README.md) | Desciframiento contable interno de QU0184, censo constructivo en Large y paquete vinculado de Leymebamba | Nivel 1 / 2 / 3 | `QU0184`, `QU0552`, `QU0505`, `QU0032`, `QU0242`/`QU0241`/`QU0244` | 🟢 Validado | Ricardo Yrupailla Meza |
| [`H-005`](./H-005-leymebamba-lc1-257-resumen-vr-y-nulo-interquipu/README.md) | Archivo provincial de Leymebamba (LC1-257): convenio interno V → R en QU0244 y control nulo inter-quipu | Nivel 1 / 2 / 3 | `QU0240`, `QU0231`, `QU0241`, `QU0242`, `QU0243`, `QU0244` (`LC1-257`) | 🟢 Validado | Ricardo Yrupailla Meza |
| [`H-006`](./H-006-incahuasi-impuestos-y-pares-duplicados/README.md) | Deducciones fijas en Incahuasi (Cañete), jerarquía de 2 niveles en QU0492 y catálogo de 21 pares físicos duplicados | Nivel 1 / 3 | `QU0488`, `QU0489`, `QU0499`, `QU0492`, `QU0048`↔`QU0346`↔`QU0223`, `QU0094`↔`QU0571`, `QU0187`↔`QU0455` | 🟢 Validado | Ricardo Yrupailla Meza |
| [`H-007`](./H-007-gramatica-imperial-del-color/README.md) | Gramática imperial del color: co-segmentación en bordes, rol de `W`, `:` (`W:KB`), `-`, giro a `KB` en L2/L3+ y acoplamiento cromático-constructivo | Nivel 1 / 3 | 356 quipus íntegros (`39 650` cuerdas en `Large`) | 🟢 Validado | Ricardo Yrupailla Meza |
| [`H-008`](./H-008-reconciliacion-contable-y-partida-doble/README.md) | Catálogo verificado de reconciliación contable, partida doble (`QU0131`), subsidiarias (`QU0184`/`QU0270`), resúmenes aislados y falsos positivos descartados | Nivel 1 / 3 | `QU0131`, `QU0184`, `QU0270`, `QU0244`, `QU0239`, `QU0343`, `QU0389`, `QU0007`, `QU0006` (descartados: `QU0048`, `QU0230`) | 🟢 Validado | Ricardo Yrupailla Meza |
| [`H-009`](./H-009-clustering-geografia-tasas-y-perfiles-repetidos/README.md) | Clustering no supervisado, geografía (controlando efecto museo), tasas exactas, perfiles proporcionales repetidos (`42/119`) y continuidad `lag-1` | Nivel 1 / 3 | 331 fichas limpias (`QU0552`, `QU0269`, `QU0153`, `QU0499`, `QU0571`, `QU0131`, `QU0161`, `QU0476`) | 🟢 Validado | Ricardo Yrupailla Meza |
| [`H-010`](./H-010-patrones-huanuco-subsidiarias-noknots-y-pares/README.md) | Pruebas formales de `presentacion-resumen.md` / `Algoritmo Detalle.md`: simetría multiescala (`55/309`), perfil ordinal local canónico corregido (`27` a `>=0.85`, `6` a `>=0.95`, `p_R6A = 0.036`), separadores `no_knots` (`p = 0.002`), `Top Cords` adyacentes (`20` quipus), pares numéricos sin color y descartes nulos vigentes | Nivel 1 / 3 | 331–357 fichas (`QU0048`↔`QU0346`, `QU0094`↔`QU0571`, `QU0290`↔`QU0291`; `6` descriptivas `H6 >= 0.95`) | 🟢 Validado | Ricardo Yrupailla Meza |
| [`H-011`](./H-011-planificacion-benford-sierra-costa-y-nudos/README.md) | Índice exploratorio de regularidad numérica (Benford, `71.4%` Lima/Ica), contraste Sierra vs. Costa, pan-imperialidad `H-007` y falsación `Par/Impar ↔ S/Z` | Nivel 1 / 2 / 3 | 356 fichas limpias (`76 960` nudos `accepted_knot`) + `QU1001` | 🟢 Validado | Ricardo Yrupailla Meza |
| [`H-012`](./H-012-redes-puruchuco-incahuasi-y-42-plantillas/README.md) | Redes inter-quipu (Puruchuco 3 niveles, nueva 2.ª cadena Incahuasi `QU0502→QU0487/499`, +3 pares nuevos) y anatomía de las 42 plantillas repetidas | Nivel 1 / 3 | Puruchuco (`QU0287`–`QU0292`), Incahuasi (`QU0502`→`QU0487`/`QU0499`), `QU0423`↔`QU0424`, `QU0161`↔`QU0191`, `QU0209`↔`QU0410`, `QU0027` | 🟢 Validado | Ricardo Yrupailla Meza |
| [`H-013`](./H-013-plantilla-m6-y-top-cords-adyacentes/README.md) | Plantilla panregional `M = 6` (control anti-museo `p = 0.0225`, `9/9` subs en ranuras `2–4`) y `Top Cords` sumadoras estrictamente adyacentes (`46/127`, `p = 0.0005`, `69.6%` en `M = 6`) | Nivel 1 / 3 | `20` fichas `M = 6` (`QU0061`, `QU0312`, `QU0343`, `QU0342`, `QU0310`, `QU0054`, `QU0211`, `QU0006`, `QU0421`) + `23` fichas `Top Cords` `U1` | 🟢 Validado | David Yrupailla Meza · Ricardo Yrupailla Meza |
| [`H-014`](./H-014-arboles-multicolores-l2-y-microestructura/README.md) | Árboles contables multicolores (`Padre L1 = ∑ Hijas L2`, Bonferroni-186), acoplamiento `Color–Cuota` anti-Simpson (`p = 4.4e-4`) y cuartetos `ABAB` (`p = 0.003`) | Nivel 1 / 3 | `QU0333` (`16/70` multi-hija, `Bonf = 0.0093`), `QU0246` y `QU0427` (espejos `1-a-1`, `Bonf = 0.0093`) + `898` grupos mixtos `U1` | 🟢 Validado | David Yrupailla Meza · Ricardo Yrupailla Meza |
| [`H-015`](./H-015-evidencia-fisica-constructiva-large/README.md) | Evidencia física constructiva en `Large`: pre-corte uniforme (`−4.07 cm`, `150/174` sin `U`; `−3.89 cm`, `154/184` admitiendo `U`, `p = 1.37e-21`), grilla métrica no circular `S` vs `L/E` (`146/153` legado; auditada en `U1`+no-`B`: `93/98` con `U`, `AUC = 0.9118`, `p = 2.26e-22`) y canutos (`QU0368`) | Nivel 1 / 3 | `373` fichas íntegras `U1` (`174`/`184` en longitud, `98`/`93` en grilla `U1`+no-`B`) y `QU0368` (`24 × 4` canutos) | 🟢 Validado | David Yrupailla Meza · Ricardo Yrupailla Meza |
| [`H-016`](./H-016-auditoria-bootcamp-local-estatal-y-multiplicidad/README.md) | Auditoría integral de `Algoritmo Detalle.md`: referencia (`4 000 / 3 880 / 4 028`), categorías locales y bloque estatal por separado, corrección conjunta **Holm-154** (`21/154` sobreviven a `0.0308`), cruces color dual/región/convergencia y matriz de cobertura | Nivel 1 / 3 | `331` fichas limpias (`149` protocolos multibloque); convergencia `4/5`: `QU0105`, `QU0413`; Top 5 `H-003`: `QU0184`, `QU0552` | 🟢 Validado | Equipo Quipu Brothers |
| [`H-017`](./H-017-bloques-y-repartos-sencillos/README.md) | Bloques y repartos a escala libre; búsqueda ampliada, QU0168 con señal individual corregida frente a mezcla de valores y QU0120 con motivos localizados; límites al conservar grupos | Nivel 1 / 3 | QU0168, QU0120; QU0184 en sensibilidad20 %, cruces parciales QU0109/QU0552 y grupos QU0493 | 🟡 Candidato de género | Equipo Quipu Brothers |

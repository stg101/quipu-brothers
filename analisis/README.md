# Análisis reproducible — Quipu Brothers

Scripts en Python de **solo lectura** sobre el corpus oficial **Open Quipu** (`recursos/oficiales/data/medium/quipus.sqlite`, `recursos/oficiales/data/large/quipus.sqlite` y `recursos/oficiales/data/modelo-huanuco/`). Ningún script modifica ni redistribuye archivos del corpus.

## Requisitos

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r analisis/requirements.txt
```

Asegúrate de haber descargado primero el corpus oficial (sección 8 de [`BASES.md`](../BASES.md)):

```bash
bash recursos/oficiales/descargar-corpus.sh
```

## Scripts del pipeline (Rondas 1–6)

| Script | Qué hace | Edición del corpus | Hallazgo asociado |
| --- | --- | --- | --- |
| [`01_controles_nulos_h6.py`](./01_controles_nulos_h6.py) | Pruebas anti-artefacto con 1 999 permutaciones: 360 permutaciones de `H6`, nulo de permutación de grupos intactos, promedios por cuerda, test de frecuencia del número 6 y cruce con cuotas. | Medium | [`H-001`](../recursos/equipo/hallazgos/H-001-jerarquia-magnitudes-y-controles-nulos/README.md) |
| [`02_detector_planificacion.py`](./02_detector_planificacion.py) | Detector transparente de aritmética de planificación/reparto (tasa base empírica 34.6%, p-valor binomial por ficha, simetría contra nulo permutacional, bipartición por espaciado y auditoría en `large`). | Medium + Large | [`H-003`](../recursos/equipo/hallazgos/H-003-qu0552-y-top5-genero-planificacion/README.md) |
| [`03_taxonomia_y_auditoria_large.py`](./03_taxonomia_y_auditoria_large.py) | Taxonomía jerárquica de las 587 fichas L1 (filtro anti-falsos-positivos), auditoría forense de integridad (`TERMINATION`, `okr_knot`, `NOTES`) en `large`, diagnóstico de `QU0552` (`PE037`) y matriz comparativa vs `QU1001`. | Medium + Large + Modelo Huánuco | [`H-002`](../recursos/equipo/hallazgos/H-002-taxonomia-y-auditoria-medium-vs-large/README.md) · [`H-003`](../recursos/equipo/hallazgos/H-003-qu0552-y-top5-genero-planificacion/README.md) |
| [`04_nulo_multidimensional.py`](./04_nulo_multidimensional.py) | Nulo multidimensional estratificado por tamaño (10 000 permutaciones) sobre `U1=332` y `U2=150` íntegros en `large`, p-valores individuales y FWER, control dependiente `S2/S5` + observabilidad `S/Z`, auditoría de gaps/tercios y sensibilidad en 18 configuraciones del Top 5. | Medium + Large | [`H-003`](../recursos/equipo/hallazgos/H-003-qu0552-y-top5-genero-planificacion/README.md) |
| [`05_desciframiento_interno.py`](./05_desciframiento_interno.py) | Desciframiento interno de `QU0552` (`TWIST`/`ATTACHMENT`/dirección de nudos y descarte nulo de `×3 ≈ 28 000`), comprobación contable de `QU0184` (`#2 = 23 500 MB` vs `17` subs `MB = 23 204`) y `QU0442`, y auditoría de quipus con bipartición `S↔Z`. | Medium + Large | [`H-003`](../recursos/equipo/hallazgos/H-003-qu0552-y-top5-genero-planificacion/README.md) · [`H-004`](../recursos/equipo/hallazgos/H-004-desciframiento-interno-y-variables-constructivas-large/README.md) |
| [`06_variables_constructivas_large.py`](./06_variables_constructivas_large.py) | Censo de variables constructivas ocultas en `large` (`ATTACHMENT R↔V`, `TWIST`, `FIBER`, saltos verticales de nudos `START_POS`), exposición del 9.º artefacto (`QU0434`, nudos `TF`), triple cerradura constructiva (`4/153`), candidato `QU0505` y archivo vinculado de Sierra (`QU0242`/`QU0241`/`QU0244`). | Medium + Large | [`H-002`](../recursos/equipo/hallazgos/H-002-taxonomia-y-auditoria-medium-vs-large/README.md) · [`H-004`](../recursos/equipo/hallazgos/H-004-desciframiento-interno-y-variables-constructivas-large/README.md) |
| [`07_leymebamba_nulo_interquipu.py`](./07_leymebamba_nulo_interquipu.py) | Análisis cuantitativo inter-quipu de los lotes `LC1-257` (6 piezas y trío atado `C/D/F`) y `LC1-109` (8 piezas) frente a 1 000 lotes externos nulos emparejados por tamaño y cobertura (FWER sobre 66 pruebas) y contraste contra `H6`. | Medium + Large | [`H-005`](../recursos/equipo/hallazgos/H-005-leymebamba-lc1-257-resumen-vr-y-nulo-interquipu/README.md) |
| [`08_leymebamba_autopsia_rv.py`](./08_leymebamba_autopsia_rv.py) | Autopsia física, estructural y etnohistórica del archivo `LC1-257` (`QU0241`, `QU0242`, `QU0244`, `QU0231`, `QU0240`, `QU0243`) en `Large`: mapa de anclajes `R`/`V`, nudos `S`/`Z`, relación `L1↔L2↔L3` y convenio `V→R` en `QU0244`. | Medium + Large | [`H-005`](../recursos/equipo/hallazgos/H-005-leymebamba-lc1-257-resumen-vr-y-nulo-interquipu/README.md) |
| [`09_clustering_geografia_y_tasas.py`](./09_clustering_geografia_y_tasas.py) | Clustering no supervisado (`Ward`, PCA y control de sesgo `AS`), PERMANOVA geográfica con permutación intra-museo (`1 999` perms), tasas porcentuales exactas (`9 999` perms, FWER) y perfiles proporcionales repetidos (`42/119` fichas). | Medium + Large | [`H-009`](../recursos/equipo/hallazgos/H-009-clustering-geografia-tasas-y-perfiles-repetidos/README.md) |
| [`10_contabilidad_restas_balances_periodos.py`](./10_contabilidad_restas_balances_periodos.py) | Barrido de restas/impuestos `a - b = c` con nulo permutacional (`500` perms, 5/7 significativos en Incahuasi), exploración de balances por gap, cuerdas-suma y autocorrelación `lag-1` entre grupos consecutivos (`37` fichas) vs hipótesis calendárica `12`/`24` grupos. | Large | [`H-006`](../recursos/equipo/hallazgos/H-006-incahuasi-impuestos-y-pares-duplicados/README.md) · [`H-009`](../recursos/equipo/hallazgos/H-009-clustering-geografia-tasas-y-perfiles-repetidos/README.md) |
| [`11_incahuasi_y_pares_duplicados.py`](./11_incahuasi_y_pares_duplicados.py) | Auditoría integral de Incahuasi (Cañete: `6/29` vs `0/558`, Fisher `p = 8.58e-9`, jerarquía de 2 niveles en *Quipu del Maní* `QU0492`, 23 quipus extra en `Large`) y catálogo verificado de `21` pares físicos duplicados con `10 000` permutaciones (`RR = 13.86×`, duplicado inédito `QU0118↔QU0458` excluido). | Medium + Large | [`H-006`](../recursos/equipo/hallazgos/H-006-incahuasi-impuestos-y-pares-duplicados/README.md) |
| [`12_gramatica_del_color.py`](./12_gramatica_del_color.py) | Gramática imperial del color sobre `356` quipus íntegros (`39 650` cuerdas): co-segmentación en bordes (`OR = 4.15`), `W` de apertura y mayor magnitud, `:` barber-pole de cierre (`W:KB` `OR = 2.54`), `-` moteado interior, giro a `KB` en L2/L3+, acoplamiento `Color ↔ R/V` (`z = +23.64`) y `Color ↔ S/Z` (`z = +15.69`) y paradoja de Simpson en cuerdas `T`. | Large | [`H-007`](../recursos/equipo/hallazgos/H-007-gramatica-imperial-del-color/README.md) |
| [`13_auditoria_reconciliacion_contable.py`](./13_auditoria_reconciliacion_contable.py) | Auditoría estricta con `1 000` permutaciones de partida doble `Debe = Haber` (`QU0131` único `1/31`, `7/8` columnas exactas), subsidiarias por color (`QU0184` remoto, `QU0270` auto-padre, `QU0048` descartado `p = 0.809`), `V→R` puro (`QU0244`) y cuerdas-resumen aisladas (`QU0239`, `QU0343`, `QU0389`, `QU0007`, `QU0006`; `QU0230` descartado). | Large | [`H-008`](../recursos/equipo/hallazgos/H-008-reconciliacion-contable-y-partida-doble/README.md) |
| [`14_patrones_modelo_huanuco_nulos.py`](./14_patrones_modelo_huanuco_nulos.py) | Pruebas con `1 999` permutaciones + FWER y máscara fija de las hipótesis de `presentacion-resumen.md`: simetría multiescala (`55/309`, `p_R6A = 0.006`), orden monótono (`p_R6A = 0.036`) y descartes de ratios `2:1`/`10:1`, orden puro de 6 categorías, forma en U y economía cromática. | Medium + Large + Modelo Huánuco | [`H-010`](../recursos/equipo/hallazgos/H-010-patrones-huanuco-subsidiarias-noknots-y-pares/README.md) |
| [`15_subsidiarias_topcords_noknots_pares.py`](./15_subsidiarias_topcords_noknots_pares.py) | Auditoría del "efecto 68 azul" (`L1` vs `L2`), Top Cords (`1/28` suma Locke), cuerdas `no_knots` como separadores de borde (`43.8%` vs `36.3%`, `p = 0.002`) y autopsia cromática/constructiva de pares duplicados (copian números, color `0–31%`). | Large | [`H-010`](../recursos/equipo/hallazgos/H-010-patrones-huanuco-subsidiarias-noknots-y-pares/README.md) |
| [`16_planificacion_benford_sierra_costa_nudos.py`](./16_planificacion_benford_sierra_costa_nudos.py) | Espectro Planificación vs. Ejecución Local (Benford + dígitos terminales, validando §4.4: `71.4%` museos Lima/Ica orgánicos), contraste binario Sierra vs. Costa (`R/V` `95%` vs `21.8%`), pan-imperialidad de `H-007`, asimetría `L` vs `S` (`16.13×`) y falsación del espejismo `Par/Impar ↔ S/Z`. | Large + Modelo Huánuco | [`H-011`](../recursos/equipo/hallazgos/H-011-planificacion-benford-sierra-costa-y-nudos/README.md) |
| [`17_redes_interquipu_y_plantillas.py`](./17_redes_interquipu_y_plantillas.py) | Detector ciego de redes inter-quipu con `4 250` controles nulos inter-sitio (redescubre Puruchuco 3 niveles `14/14`, descubre 2.ª cadena Incahuasi `QU0502→QU0487/499` y 3 pares nuevos) + anatomía operativa de las 42 plantillas de `H-009` (`QU0027` `12:4:2:1`). | Medium + Large | [`H-012`](../recursos/equipo/hallazgos/H-012-redes-puruchuco-incahuasi-y-42-plantillas/README.md) |
| [`14_ronda6_categorias_locales_arboles_y_constructivo.py`](./14_ronda6_categorias_locales_arboles_y_constructivo.py) | Ronda 6: enriquecimiento de `Top Cords` sumadoras sobre grupos `M = 6` (`53/79`, `p = 6.4e-30`), árboles multicolores `Padre L1 = ∑ Hijas L2` (`QU0333`, `QU0246`, `QU0427`, `QU0142`), acoplamiento intra-grupo color–cuota (`p = 0.0005`), pre-instalación física de cuerdas cero (`−4.07 cm`, `p = 9.0e-24`), grilla métrica en clúster único (`AUC > 0.90`) y canutos (`QU0368`). | Medium + Large | [`H-010`](../recursos/equipo/hallazgos/H-010-arquitectura-6-categorias-y-top-cords/README.md) · [`H-011`](../recursos/equipo/hallazgos/H-011-arboles-multicolores-l2-y-microestructura-cuotas/README.md) · [`H-012`](../recursos/equipo/hallazgos/H-012-algoritmo-constructivo-longitud-grilla-y-canutos/README.md) |
| [`18_exportar_datos_demo.py`](./18_exportar_datos_demo.py) | Exporta el paquete derivado `demo/data/quipu_demo_bundle.{json,js}` para la Demo Interactiva (métricas agregadas y 10 especímenes de caso de estudio, sin redistribuir tablas crudas del corpus). | Medium + Large + Modelo Huánuco | [`demo/`](../demo/README.md) |

## Ejecución

Desde la raíz del repositorio:

```bash
# Rondas 1–2
python3 analisis/01_controles_nulos_h6.py
python3 analisis/02_detector_planificacion.py
python3 analisis/03_taxonomia_y_auditoria_large.py

# Ronda 3
python3 analisis/04_nulo_multidimensional.py
python3 analisis/05_desciframiento_interno.py
python3 analisis/06_variables_constructivas_large.py

# Ronda 4 (Leymebamba LC1-257 / LC1-109)
python3 analisis/07_leymebamba_nulo_interquipu.py
python3 analisis/08_leymebamba_autopsia_rv.py

# Ronda 5 (Patrones corpus-wide, Incahuasi, pares, gramática del color y reconciliación)
python3 analisis/09_clustering_geografia_y_tasas.py
python3 analisis/10_contabilidad_restas_balances_periodos.py
python3 analisis/11_incahuasi_y_pares_duplicados.py
python3 analisis/12_gramatica_del_color.py
python3 analisis/13_auditoria_reconciliacion_contable.py

# Ronda 6 (Hipótesis presentacion-resumen.md, Benford, Sierra vs Costa, redes Puruchuco/Incahuasi, 42 plantillas y arquitectura M=6/árboles/constructivo)
python3 analisis/14_patrones_modelo_huanuco_nulos.py
python3 analisis/15_subsidiarias_topcords_noknots_pares.py
python3 analisis/16_planificacion_benford_sierra_costa_nudos.py
python3 analisis/17_redes_interquipu_y_plantillas.py
python3 analisis/14_ronda6_categorias_locales_arboles_y_constructivo.py

# Exportar datos derivados para la Demo Interactiva (demo/)
python3 analisis/18_exportar_datos_demo.py
```

Las salidas completas de ejecución se escriben por defecto en `/tmp/quipu-analisis/` (o en la ruta indicada por `QUIPU_OUT_DIR`) para no contaminar el repositorio. Las tablas resumidas derivadas viven en `recursos/equipo/hallazgos/H-00X-.../datos/`.

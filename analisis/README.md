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

## Scripts del pipeline (Rondas 1–6 y Auditoría Bootcamp)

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
| [`14_patrones_modelo_huanuco_nulos.py`](./14_patrones_modelo_huanuco_nulos.py) | Pruebas con `1 999` permutaciones + FWER y máscara fija de `presentacion-resumen.md` / `Algoritmo Detalle.md`: simetría multiescala (`55/309`, `p_R6A = 0.006`), **perfil ordinal local canónico corregido `H6 = [360, 440, 240, 180, 40, 120]`** (`27` a `>=0.85` y `6` a `>=0.95`, `p_R6A = 0.036`; protocolo [`14_protocolo_correccion_bootcamp.json`](./14_protocolo_correccion_bootcamp.json), tests [`test_14_referencia_bootcamp.py`](./test_14_referencia_bootcamp.py), sensibilidad opcional `QUIPU_EXCLUDE_UNFINISHED=1`), orden monótono (`p_R6A = 0.036`) y descartes de ratios `2:1`/`10:1`, `bloques_declarados`, forma en U y economía cromática. | Medium + Large + Modelo Huánuco | [`H-010`](../recursos/equipo/hallazgos/H-010-patrones-huanuco-subsidiarias-noknots-y-pares/README.md) · [`H-016`](../recursos/equipo/hallazgos/H-016-auditoria-bootcamp-local-estatal-y-multiplicidad/README.md) |
| [`15_subsidiarias_topcords_noknots_pares.py`](./15_subsidiarias_topcords_noknots_pares.py) | Auditoría del "efecto 68 azul" (`L1` vs `L2`), Top Cords adyacentes (`20` quipus tras corregir adyacencia y `okr_level=1, cls='T'`), cuerdas `no_knots` como separadores de borde (`43.8%` vs `36.3%`, `p = 0.002`) y autopsia cromática/constructiva de pares duplicados (copian números, color `0–31%`). | Large | [`H-010`](../recursos/equipo/hallazgos/H-010-patrones-huanuco-subsidiarias-noknots-y-pares/README.md) · [`H-013`](../recursos/equipo/hallazgos/H-013-plantilla-m6-y-top-cords-adyacentes/README.md) |
| [`16_planificacion_benford_sierra_costa_nudos.py`](./16_planificacion_benford_sierra_costa_nudos.py) | Espectro Planificación vs. Ejecución Local (Benford + dígitos terminales, validando §4.4: `71.4%` museos Lima/Ica orgánicos), contraste binario Sierra vs. Costa (`R/V` `95%` vs `21.8%`), pan-imperialidad de `H-007`, asimetría `L` vs `S` (`16.13×`) y falsación del espejismo `Par/Impar ↔ S/Z`. | Large + Modelo Huánuco | [`H-011`](../recursos/equipo/hallazgos/H-011-planificacion-benford-sierra-costa-y-nudos/README.md) |
| [`17_redes_interquipu_y_plantillas.py`](./17_redes_interquipu_y_plantillas.py) | Detector ciego de redes inter-quipu con `4 250` controles nulos inter-sitio (redescubre Puruchuco 3 niveles `14/14`, descubre 2.ª cadena Incahuasi `QU0502→QU0487/499` y 3 pares nuevos) + anatomía operativa de las 42 plantillas de `H-009` (`QU0027` `12:4:2:1`). | Medium + Large | [`H-012`](../recursos/equipo/hallazgos/H-012-redes-puruchuco-incahuasi-y-42-plantillas/README.md) |
| [`19_m6_topcords_arboles_y_constructivo.py`](./19_m6_topcords_arboles_y_constructivo.py) | Re-validación estricta en `U1`: plantilla panregional `M = 6` anti-museo (`p = 0.0225`, `9/9` subs en ranuras `2–4`) + `Top Cords` adyacentes (`46/127`, `p = 0.0005`, `69.6%` en `M = 6`), árboles multicolores `L1 = ∑ L2` con Bonferroni-186 (`QU0333`, `QU0246`, `QU0427`), `Color–Cuota` pareado anti-Simpson (`p = 4.4e-4`), permutación intra-grupo `ABAB` (`p = 0.003`), `CORD_LENGTH` borde vs interior (`p = 8.99e-24`), grilla métrica no circular `S` vs `L/E` (`AUC = 0.910`, alcance auditado en `23`) y canutos (`QU0368`). | Large | [`H-013`](../recursos/equipo/hallazgos/H-013-plantilla-m6-y-top-cords-adyacentes/README.md) · [`H-014`](../recursos/equipo/hallazgos/H-014-arboles-multicolores-l2-y-microestructura/README.md) · [`H-015`](../recursos/equipo/hallazgos/H-015-evidencia-fisica-constructiva-large/README.md) |
| [`20_categorias_locales_bootcamp.py`](./20_categorias_locales_bootcamp.py) | Auditoría de las 6 categorías locales por separado (`B = 4 999`, `110` contrastes, protocolo [`20_protocolo_categorias_locales.json`](./20_protocolo_categorias_locales.json), `40` controles sintéticos): escala libre, tolerancias `0/5/10/20%`, nulos separados de agrupación vs orden intragrupo y subsidiarias (`U` conservado). | Medium + Large + Modelo Huánuco | [`H-016`](../recursos/equipo/hallazgos/H-016-auditoria-bootcamp-local-estatal-y-multiplicidad/README.md) |
| [`21_arquitectura_estatal_bootcamp.py`](./21_arquitectura_estatal_bootcamp.py) | Auditoría del bloque estatal (3 pares distintos), pareja terminal bidireccional (`500/500`) y jerarquía espacial por 1 y 2 mayores huecos reales (`START_POSITION - END_POSITION`, `44` contrastes, protocolo [`21_protocolo_arquitectura_estatal.json`](./21_protocolo_arquitectura_estatal.json), `--permutations 4999` opcional para refinamiento Monte Carlo). | Medium + Large + Modelo Huánuco | [`H-016`](../recursos/equipo/hallazgos/H-016-auditoria-bootcamp-local-estatal-y-multiplicidad/README.md) |
| [`22_auditoria_referencia_bootcamp.py`](./22_auditoria_referencia_bootcamp.py) | Auditoría de fuentes (`Algoritmo Detalle.md`, diapositivas, `cords.csv`, `model_group_spacing.csv`, `okr_termination_dc.csv`): separación aritmética `4 000 / 3 880 / 4 028 / +30`, vector canónico vs legado del `14` y definición oficial de `U = unfinished` (tests [`test_22_auditoria_referencia_bootcamp.py`](./test_22_auditoria_referencia_bootcamp.py)). | Large + Modelo Huánuco | [`H-016`](../recursos/equipo/hallazgos/H-016-auditoria-bootcamp-local-estatal-y-multiplicidad/README.md) |
| [`23_sensibilidad_fisica_bootcamp.py`](./23_sensibilidad_fisica_bootcamp.py) | Auditoría en solo lectura del alcance físico de `H-015` (tests [`test_23_sensibilidad_fisica_bootcamp.py`](./test_23_sensibilidad_fisica_bootcamp.py)): reproducción `34/34` del legado, sensibilidad de `CORD_LENGTH` admitiendo `U` (`154/184`, `p = 1.37e-21`) y corrección del alcance de `strict_tiers` a `U1` + terminaciones no-`B` (`93/98` con `U`, `88/93` sin `U`, `p <= 5.56e-21`). | Large | [`H-015`](../recursos/equipo/hallazgos/H-015-evidencia-fisica-constructiva-large/README.md) · [`H-016`](../recursos/equipo/hallazgos/H-016-auditoria-bootcamp-local-estatal-y-multiplicidad/README.md) |
| [`24_multiplicidad_conjunta_bootcamp.py`](./24_multiplicidad_conjunta_bootcamp.py) | Consolidación y corrección conjunta **Holm-154** sobre los `110 + 44` contrastes de `20 + 21` comparando resolución original (`21: B=1999`) vs refinamiento Monte Carlo homogéneo (`21: B=4999`, `21/154` sobreviven a `Holm-154 = 0.0308`; tests [`test_24_multiplicidad_conjunta_bootcamp.py`](./test_24_multiplicidad_conjunta_bootcamp.py)). | Salidas agregadas `20` + `21` | [`H-016`](../recursos/equipo/hallazgos/H-016-auditoria-bootcamp-local-estatal-y-multiplicidad/README.md) |
| [`25_cruce_bootcamp_color_region_convergencia.py`](./25_cruce_bootcamp_color_region_convergencia.py) | Cruces complementarios del Bootcamp (`B = 4 999`, tests [`test_25_cruce_bootcamp.py`](./test_25_cruce_bootcamp.py)): complementariedad dual cromática (`:`/`-` intra-quipu), contraste regional Sierra vs. Costa / Lima–Ica estratificado por tamaño y convergencia de los 5 motivos Bootcamp + contraste con el Top 5 `H-003`. | Medium + Large + salidas `14`/`20`/`21` | [`H-016`](../recursos/equipo/hallazgos/H-016-auditoria-bootcamp-local-estatal-y-multiplicidad/README.md) |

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

# Ronda 6 (Hipótesis presentacion-resumen.md, Benford, Sierra vs Costa, redes Puruchuco/Incahuasi y 42 plantillas)
python3 analisis/14_patrones_modelo_huanuco_nulos.py
python3 analisis/15_subsidiarias_topcords_noknots_pares.py
python3 analisis/16_planificacion_benford_sierra_costa_nudos.py
python3 analisis/17_redes_interquipu_y_plantillas.py

# Consolidación re-validada (M=6 anti-museo + Top Cords adyacentes, árboles Bonferroni-186 y física no circular)
python3 analisis/19_m6_topcords_arboles_y_constructivo.py

# Auditoría Bootcamp (Algoritmo Detalle.md: referencia, corrección 14, local, estatal, física H-015, Holm-154 y cruces)
python3 -m unittest discover -s analisis -p 'test_*.py'
python3 analisis/22_auditoria_referencia_bootcamp.py
QUIPU_OUT_DIR=/tmp/quipu-bootcamp-audit/r6-corregida python3 analisis/14_patrones_modelo_huanuco_nulos.py
python3 analisis/20_categorias_locales_bootcamp.py --tests-only
python3 analisis/20_categorias_locales_bootcamp.py
python3 analisis/21_arquitectura_estatal_bootcamp.py --self-test
python3 analisis/21_arquitectura_estatal_bootcamp.py
python3 analisis/21_arquitectura_estatal_bootcamp.py --permutations 4999 --out-dir /tmp/quipu-bootcamp-audit/state-b4999
python3 analisis/23_sensibilidad_fisica_bootcamp.py
python3 analisis/24_multiplicidad_conjunta_bootcamp.py
python3 analisis/25_cruce_bootcamp_color_region_convergencia.py
```

Las salidas completas de ejecución se escriben por defecto en `/tmp/quipu-analisis/` y `/tmp/quipu-bootcamp-audit/` (o en la ruta indicada por `QUIPU_OUT_DIR`) para no contaminar el repositorio ni exponer inventarios por cuerda. Las tablas resumidas derivadas viven en `recursos/equipo/hallazgos/H-0XX-.../datos/`.

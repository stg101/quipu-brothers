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

## Scripts del pipeline (Rondas 1–3)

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
```

Las salidas completas de ejecución se escriben por defecto en `/tmp/quipu-analisis/` (o en la ruta indicada por `QUIPU_OUT_DIR`) para no contaminar el repositorio. Las tablas resumidas derivadas viven en `recursos/equipo/hallazgos/H-00X-.../datos/`.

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

## Scripts del avance inicial (Rondas 1–2)

| Script | Qué hace | Edición del corpus | Hallazgo asociado |
| --- | --- | --- | --- |
| [`01_controles_nulos_h6.py`](./01_controles_nulos_h6.py) | Pruebas anti-artefacto con 1 999 permutaciones: 360 permutaciones de `H6`, nulo de permutación de grupos intactos, promedios por cuerda, test de frecuencia del número 6 y cruce con cuotas. | Medium | [`H-001`](../recursos/equipo/hallazgos/H-001-jerarquia-magnitudes-y-controles-nulos/README.md) |
| [`02_detector_planificacion.py`](./02_detector_planificacion.py) | Detector transparente de aritmética de planificación/reparto (tasa base empírica 34.6%, p-valor binomial por ficha, simetría contra nulo permutacional, bipartición por espaciado y auditoría en `large`). | Medium + Large | [`H-003`](../recursos/equipo/hallazgos/H-003-qu0552-y-top5-genero-planificacion/README.md) |
| [`03_taxonomia_y_auditoria_large.py`](./03_taxonomia_y_auditoria_large.py) | Taxonomía jerárquica de las 587 fichas L1 (filtro anti-falsos-positivos), auditoría forense de integridad (`TERMINATION`, `okr_knot`, `NOTES`) en `large`, diagnóstico completo de `QU0552` (`PE037`) y matriz comparativa vs `QU1001`. | Medium + Large + Modelo Huánuco | [`H-002`](../recursos/equipo/hallazgos/H-002-taxonomia-y-auditoria-medium-vs-large/README.md) · [`H-003`](../recursos/equipo/hallazgos/H-003-qu0552-y-top5-genero-planificacion/README.md) |

## Ejecución

Desde la raíz del repositorio:

```bash
# 1. Controles nulos y especificidad de H6 (~20-40 s; genera reporte y JSON en /tmp/quipu-analisis/)
python3 analisis/01_controles_nulos_h6.py

# 2. Detector de género planificación y auditoría Large (~5 s)
python3 analisis/02_detector_planificacion.py

# 3. Taxonomía estructural, auditoría forense Large y matriz Top 8 (~5 s)
python3 analisis/03_taxonomia_y_auditoria_large.py
```

Las salidas completas de ejecución se escriben por defecto en `/tmp/quipu-analisis/` (o en la ruta indicada por `QUIPU_OUT_DIR`) para no contaminar el repositorio. Las tablas resumidas derivadas viven en `recursos/equipo/hallazgos/H-00X-.../datos/`.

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
| 🟢 Validado | Supera los controles; hay evidencia sólida. |
| ⚪ Descartado | Se revisó y no se sostiene (se deja registrado igual). |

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

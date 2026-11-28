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
| [H-001](./H-001-plantilla-6-categorias/README.md) | Plantilla panregional estandarizada de 6 ranuras posicionales (`M = 6`) | Nivel 1 y 3 | 16 quipus en 9 museos (`p = 0.0080`; subs `p = 0.0002`) | 🟢 Validado | Quipu Brothers |
| [H-002](./H-002-genero-planificacion-decimal/README.md) | Género de "Quipus de Planificación Decimal" (múltiplos de 10) | Nivel 1 y 3 | 91 quipus (`p < 1e-4`), núcleo de 28 (`≥60%` m10) | 🟢 Validado | Quipu Brothers |
| [H-003](./H-003-dualidad-balance-mitades/README.md) | Dualidad estructural: balance en dos mitades (~50/50) en límites de grupo | Nivel 1 y 3 | 29/47 completos (`p = 0.0020`), 64/113 (`p = 0.0290`) | 🟢 Validado | Quipu Brothers |
| [H-004](./H-004-candidatos-genero-huanuco/README.md) | Top 5 candidatos arqueológicos al género del modelo de Huánuco | Nivel 2 | `QU0168`, `QU0150`, `QU0112`, `QU0365`, `QU0568` (`p ≤ 0.0074`) | 🟢 Validado | Quipu Brothers |
| [H-005](./H-005-controles-negativos-alternancia-espaciado/README.md) | Controles negativos: alternancia 2-colores y corte de 3 bloques por espaciado | Nivel 3 | Corpus completo (`588` fichas KH) | ⚪ Descartado | Quipu Brothers |

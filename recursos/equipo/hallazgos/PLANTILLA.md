# H-00X — <título corto del patrón>

| Campo | Valor |
| --- | --- |
| **Estado** | 🟡 Candidato / 🔵 En validación / 🟢 Validado / 🟠 No concluyente / ⚪ Descartado |
| **Pregunta guía** | Nivel 1 / 2 / 3 |
| **Autor(es)** | Nombre |
| **Fecha** | AAAA-MM-DD |
| **Edición del corpus** | Small / Medium / Large |
| **Quipus involucrados** | `quipu_id` o `okr_id` (lista) |
| **Uso de IA** | Ninguno / herramienta y en qué parte del hallazgo (ej. "Claude Code: consulta SQL") |

> Si usaste IA para encontrar o analizar este patrón, decláralo arriba **y** agrega la fila correspondiente en la tabla "Declaración de uso de IA" del [README](../../../README.md) (bases, sección 9).

## Descripción del patrón

Qué se observó, en palabras propias. ¿Es estructural, numérico o cromático? ¿Cómo se relaciona con el modelo del Quipu de Huánuco (bloques ~2 000; estatal 2 000 / local 1 880)?

## Evidencia

Los números/tablas que respaldan el patrón. Adjunta las tablas derivadas en `datos/` y los gráficos en `figuras/`.

- …

## Cómo reproducirlo

Pasos exactos: consulta SQL o script, y sobre qué edición del corpus se corre.

```sql
-- ejemplo
SELECT quipu_id, total_value FROM cords WHERE ...;
```

## Controles e incertidumbre (¿no es azar?)

Qué se hizo para descartar que el patrón aparezca por casualidad (líneas base aleatorias, conteos esperados, cuántos quipus lo cumplirían por azar, etc.). Clave para la pregunta guía 3.

Publicar magnitudes continuas, cobertura, nulo y familia de pruebas. Una p ajustada alta no es probabilidad de falsedad ni basta para descartar el patrón. Si la evidencia es insuficiente, explicar qué queda no concluyente; si se descarta, identificar el error o incompatibilidad concreta. Las tasas de simulación deben distinguirse del rendimiento real en el corpus.

## Siguientes pasos / notas

- …

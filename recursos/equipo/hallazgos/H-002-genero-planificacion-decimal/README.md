# H-002 — Género de "Quipus de Planificación Decimal" (múltiplos de 10)

| Campo | Valor |
| --- | --- |
| **Estado** | 🟢 Validado |
| **Pregunta guía** | Nivel 1 y Nivel 3 |
| **Autor(es)** | Quipu Brothers (con apoyo de Antigravity / Gemini) |
| **Fecha** | 2026-11-28 |
| **Edición del corpus** | Medium / Large (`quipu` y `cord`, 445 fichas elegibles con ≥10 cuerdas positivas de nivel 1) |
| **Quipus involucrados** | 91 quipus significativos (`p < 1e-4`), destacando 28 con ≥60% múltiplos de 10: `QU0442`, `QU0568`, `QU0449`, `QU0112`, `QU0386`, `QU0375`, `QU0434`, `QU0450`, `QU0269`, `QU0113`, `QU0168`, `QU0371`, `QU0184`, `QU0150`, `QU0431`, `QU0425`, `QU0365` |
| **Uso de IA** | Antigravity (Gemini): formulación de la métrica de redondeo decimal, prueba binomial exacta con corrección de Bonferroni y análisis de procedencias. |

## Descripción del patrón

En la presentación oficial del modelo (`Algoritmo.Bootcamp.md`, diapositiva 8), el Quipu de Huánuco (`QU1001`) se define como un **quipu de planificación estatal** (reparto de cuotas laborales). Como consecuencia directa de ese género administrativo, **25 de sus 26 cuerdas de nivel 1 (96.2%) son múltiplos exactos de 10** (y también de 20: `400, 150, 200, 120, 60, 40, 240, 500`), con una única cuerda de ajuste/ejecución (`68`).

Al medir la proporción de múltiplos de 10 en todas las fichas del corpus con al menos 10 cuerdas positivas de nivel 1 (`N = 445`), el corpus **no es homogéneo**: existe un subconjunto bien definido de **91 quipus (20.4%)** con un exceso estadísticamente extremo de múltiplos de 10 (y **28 quipus** con ≥60% de múltiplos de 10). Este rasgo numérico actúa como un **filtro natural de género** para distinguir quipus de *planificación/cuotas* (el género de Huánuco) de quipus de *censo/ejecución* (dígitos finales irregulares).

## Evidencia

- **Fichas evaluadas:** `445` fichas KH con `≥ 10` cuerdas de nivel 1 con `total_value > 0`.
- **Significativos tras corrección de Bonferroni (`p < 1e-4`):** **`91` fichas (`20.4%`)**.
- **Núcleo de alta redondez (`≥ 60%` múltiplos de 10):** **`28` fichas**.
- **Concentración geográfica de las 91 fichas decimales:**
  - Pachacamac: **17**
  - Incahuasi: **9**
  - Ica / Ocucaje / Ullujalla: **12** (`Ica: 6`, `Ullujalla: 3`, `Callango/Ocucaje: 3`)
  - Márquez: **5**
  - Huacho: **4**
  - Sin procedencia registrada: **22**
- **Relación con simetría de pares:** los 28 quipus con ≥60% múltiplos de 10 presentan mayor tasa de valores iguales adyacentes (`18.8%`) que el resto del corpus (`13.3%`).

## Cómo reproducirlo

Sobre `medium/quipus.sqlite` o `large/quipus.sqlite`:

```sql
SELECT
  q.quipu_id,
  c.record_index,
  q.provenance,
  COUNT(*) AS n_pos,
  SUM(CASE WHEN c.total_value % 10 = 0 THEN 1 ELSE 0 END) AS k_m10,
  SUM(CASE WHEN c.total_value % 20 = 0 THEN 1 ELSE 0 END) AS k_m20,
  ROUND(1.0 * SUM(CASE WHEN c.total_value % 10 = 0 THEN 1 ELSE 0 END) / COUNT(*), 3) AS frac_m10,
  SUM(c.total_value) AS total_sum
FROM cord c
JOIN quipu q ON q.quipu_id = c.quipu_id
WHERE c.okr_level = 1 AND c.total_value IS NOT NULL AND c.total_value > 0
GROUP BY q.quipu_id, c.record_index
HAVING n_pos >= 10 AND frac_m10 >= 0.60
ORDER BY frac_m10 DESC, n_pos DESC;
```

Para cada ficha con `n_pos ≥ 10`, calcular la cola superior binomial `P(X ≥ k_m10 | n = n_pos, p = 0.10)` y filtrar `p < 1e-4` (umbral Bonferroni para 445 pruebas a `α = 0.05` es `1.12e-4`).

## Controles e incertidumbre (¿no es azar?)

- **Línea base nula:** si los últimos dígitos fueran uniformes (`p = 0.10`), bajo el umbral `p < 1e-4` esperaríamos `< 0.05` falsos positivos en 445 fichas; observamos **91**.
- **Límites:** un valor que termina en `0` también puede ocurrir por ausencia de nudos simples (unidades = 0) debido a conservación o a escalas de registro (p. ej. registrar en decenas). Sin embargo, la concentración en centros administrativos incas (Pachacamac, Incahuasi, Ica) y la presencia conjunta de múltiplos de 20 y 50 respaldan la interpretación de cuotas planificadas.

## Siguientes pasos / notas

- Cruzar este filtro de género decimal con el hallazgo de dualidad 50/50 (`H-003`) para priorizar los candidatos al género de Huánuco (`H-004`).

# H-003 — Dualidad estructural: balance en dos mitades (~50/50) en límites de grupo

| Campo | Valor |
| --- | --- |
| **Estado** | 🟢 Validado |
| **Pregunta guía** | Nivel 1 y Nivel 3 |
| **Autor(es)** | Quipu Brothers (con apoyo de Antigravity / Gemini) |
| **Fecha** | 2026-11-28 |
| **Edición del corpus** | Medium / Large (`cord`, `N = 47` fichas completas y `N = 113` con ≥90% cobertura, `≥ 4` grupos físicos) |
| **Quipus involucrados** | 29 de 47 fichas completas (y 64 de 113 con ≥90% cobertura), incluyendo `QU0168`, `QU0449`, `QU0568`, `QU0365`, `QU0434`, `QU0120`, `QU0161` |
| **Uso de IA** | Antigravity (Gemini): implementación de prueba de corte en límite de grupo y controles de permutación de orden de grupos (1 000 permutaciones). |

## Descripción del patrón

Una característica central del modelo etnohistórico de Huánuco (`QU1001`) es la **organización dual en dos mitades casi simétricas**: bloque estatal (`2 000`, 51.5%) y bloque local (`1 880`, 48.5%), con un desvío de apenas `1.5%` respecto del 50/50.

Para probar si esta dualidad es una regularidad real del corpus y no una coincidencia aritmética, evaluamos en cada ficha si existe un **límite físico entre grupos consecutivos** (`okr_group_id`) que divida la suma acumulada del quipu dentro de `±5%` del 50/50 (rango `45/55` a `55/45`), y lo comparamos contra permutaciones aleatorias del orden de esos mismos grupos.

**Resultado:** el orden físico real de los grupos en el corpus produce balances `50/50` (±5%) **significativamente más a menudo que el azar**, lo que respalda la presencia de organización dual (Hanansaya/Hurinsaya o Estatal/Local) en el corpus arqueológico.

## Evidencia

| Muestra | Fichas (`≥4` grupos) | Observado (±5% de 50/50) | Esperado al azar (permutación de grupos) | `p`-valor |
| --- | ---: | ---: | ---: | ---: |
| **100% valores disponibles** | 47 | **29 (61.7%)** | 20.8 (44.3%) | **`0.0020`** (500 perms) |
| **≥90% valores disponibles** | 113 | **64 (56.6%)** | 56.0 (49.5%) | **`0.0290`** (1 000 perms) |

- Desvío medio al mejor corte en `N = 113`: observado `7.89%` vs nulo `8.48%` (`p = 0.0889`).
- **Control físico sobre `group_spacing_cm`:** entre las 64 fichas balanceadas con dato de espaciado, el corte 50/50 tuvo un espaciado mayor al promedio de los demás cortes en `26/64 (40.6%)`. Es decir, el balance dual se refleja en el **ordenamiento acumulado de los grupos**, pero no exige que el corte 50/50 sea siempre el mayor espacio físico en la cuerda principal.

## Cómo reproducirlo

1. Tomar de `cord` (`medium/quipus.sqlite` o `large/quipus.sqlite`) todas las fichas KH con `≥ 4` grupos físicos (`okr_level = 1 AND okr_group_id > 0`) y `100%` (o `≥ 90%`) de `total_value IS NOT NULL`.
2. Calcular la suma de cada grupo en su orden original (`MIN(recorded_order)`).
3. Hallar `bestDiff = min_i |sum(g_1..g_i) / total - 0.5|`.
4. Contar cuántas fichas cumplen `bestDiff <= 0.05`.
5. Repetir permutando aleatoriamente el orden de las sumas de grupo dentro de cada ficha (1 000 iteraciones, semilla `27112026`) y calcular `p = (1 + #{nulo >= obs}) / (N_perm + 1)`.

## Controles e incertidumbre (¿no es azar?)

- **Por qué el control es exigente:** permutar el orden de los grupos conserva exactamente la cantidad de grupos y las sumas individuales de cada grupo; solo destruye el **ordenamiento físico elegido por el khipukamayuq**. Aun así, el orden real supera al azar (`p = 0.0020` en completos).
- **Límites:** en un umbral más estrecho (`±3%`), la diferencia en `N = 113` no alcanza significancia (`44` vs `42.1`, `p = 0.3756`), coherente con que los quipus reales (igual que Huánuco: 51.5% / 48.5%) no son aritméticamente exactos al 50.0% sino balanceados en un rango aproximado.

## Siguientes pasos / notas

- Combinar este criterio con `H-002` (género decimal) y revisar si en las fichas balanceadas ambas mitades muestran correspondencia de color o de cantidad de grupos (`H-004`).

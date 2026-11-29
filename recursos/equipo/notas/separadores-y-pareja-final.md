# Separadores físicos y pareja final: indicador complementario

Codex (OpenAI), 29 de noviembre de 2026; implementación, revisión y documentación declaradas por componente. Indicador descriptivo, sin nuevo p-valor.

La referencia de Huánuco propone una jerarquía: huecos menores entre categorías, uno intermedio entre los bloques estatal y local y el mayor antes del cierre 500/500. El espaciado del modelo es didáctico; no se utiliza como medición física positiva. En piezas arqueológicas se consultan límites reales de clústeres.

Ya se habían evaluado la pareja terminal y la jerarquía de dos mayores huecos en el módulo 21, y la adyacencia numérica de bloques y pareja final en el 28. El catálogo 33 publicaba el hueco del corte y el cierre por separado. Este módulo reúne esas pistas en cada testigo, sin atribuir nombres administrativos.

## Indicadores que se muestran

- **Pareja final semejante:** últimas dos L1 conocidas, cada una ≥10 y error simétrico ≤10 %. No exige 500 ni sustituye un extremo desconocido por otro interior. Se conserva el error continuo.
- **Separadores:** hueco en el corte A/B y antes de la primera cuerda de la pareja final, medidos como START_POSITION − END_POSITION entre clústeres. Si una frontera cae dentro de un clúster, no hay medición equivalente y se marca NE. No se usa SPACING ni cero como sustituto.
- **Jerarquía relativa:** hueco de cierre > hueco A/B > mediana de los demás huecos del tramo. Se publican tamaños, cocientes y cobertura. No exige que los dos sean máximos únicos de toda la pieza. Si falta un hueco pertinente, queda NE.
- **Alineación:** el bloque B debe terminar exactamente antes de las dos últimas cuerdas. Una pareja situada más lejos es coexistencia, no esta arquitectura contigua.
- **Combinación:** reparto numérico + jerarquía + alineación + pareja semejante. Es una etiqueta descriptiva, no votos independientes ni una nueva validación estadística.

SI significa que ese testigo cumple la definición; NO, que alguna condición observada no la cumple; NE, que falta información necesaria. Un NO no refuta que otro tramo o un registro mejor conserve una estructura semejante.

## Testigos numéricos principales

| Pieza | Hueco A/B | Hueco antes del cierre | Pareja final | B pegado al cierre | Jerarquía | Combinación |
| --- | --- | --- | --- | --- | --- | --- |
| QU0120 | 1 cm | NE | NE | NO | NE | NO |
| QU0168 | 0.5 cm | 0.5 cm | NO | NO | NO | NO |

La tabla completa conserva también comparaciones y sensibilidad al 20 %. La combinación no aparece en los testigos principales actuales. En QU0120 el cierre numérico no es evaluable; en QU0168 la pareja final observada difiere mucho más del margen. Ninguno de los bloques seleccionados termina justo antes de la pareja final. Estas limitaciones no eliminan su parecido de reparto.

Este análisis no repite toda la búsqueda del corpus ni añade significación por buscar geometrías favorables: utiliza los testigos ya seleccionados. Para validar un nuevo detector que elija segmentos por esta combinación habría que repetir también esa elección física/numeral en los controles. El módulo 21 tenía además cobertura limitada (15/7 casos geométricos), y exigir pieza completa y máximos únicos no es lo mismo que esta inspección local.

```sh
python3 -m unittest discover -s analisis -p 'test_34_*.py'
python3 analisis/34_separadores_y_cierre.py
```

La salida es [una tabla derivada](./datos/busqueda-ampliada/34_separadores_y_cierre.csv), sin inventarios de cuerdas. Requiere el catálogo privado 33 y el corpus oficial local, cuyo hash se verifica. [Catálogo principal](./catalogo-de-compatibilidad-con-el-modelo.md).

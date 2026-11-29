# Totales, millares tentativos y particiones iguales

Consulta exploratoria del 29 de noviembre de 2026. Uso de IA: Codex (OpenAI), diseño y ejecución de los módulos 26/27, pruebas y documentación; declarado por componente en el README. **No identifica funciones estatales/locales ni modifica las conclusiones de la demo.**

## Qué se había probado y qué añade esta consulta

[H-009](../hallazgos/H-009-clustering-geografia-tasas-y-perfiles-repetidos/README.md) ya contrastaba porcentajes sobre totales **internos** y perfiles proporcionales repetidos. Sus tres resultados de tasas exactas describen cuotas uniformes; no validan un presupuesto externo de huarangas. [H-016](../hallazgos/H-016-auditoria-bootcamp-local-estatal-y-multiplicidad/README.md) incluye una prueba geométrica del esquema ideal 1500/1500/1000, con cobertura insuficiente:15 fichas con mayor hueco único y 7 con dos mayores huecos únicos.

La [referencia histórica](../../oficiales/Algoritmo.Bootcamp/Algoritmo%20Detalle.md) describe cuatro **huarangas**, una base de planificación de 4000 unidades. No implica que la suma de cualquier pieza arqueológica sea su población de referencia. Tampoco equivale a dos mitades 2000/2000 automáticamente: la exposición separa 1500 estatal,1500 local y 1000 de síntesis, mientras los 23 servicios enumerados suman 3880.

Esta consulta distingue tres preguntas: qué sumas observamos, si aparecen dos secciones contiguas con sumas semejantes y si un millar cercano sirve como referencia aritmética para las partes.

## Los porcentajes cómodos del modelo

De los 23 valores base,16 son porcentajes enteros de 4000; los 23 encajan en pasos de 0,25 puntos porcentuales. Por ejemplo,400 es 10%,40 es 1% y 150 es 3,75%.

La equivalencia es exacta: porcentaje entero de 4000 significa múltiplo de 40; paso de 0,25% significa múltiplo de 10. No son evidencias independientes del redondeo decimal ya observado. Se conserva 3880: los porcentajes suman 97%, sin inventar los 120 faltantes.

## Qué permite el corpus conservador

Se reutilizan las 331 fichas del módulo 21, con el mismo tratamiento de rotura, `U=unfinished` y `NULL≠0`. Solo 27 tienen **todas** sus L1 utilizables y con valor; sus 27 sumas son distintas. No hay un total completo modal que permita inferir «las cantidades incas más usadas».

Sí hay 1296 grupos válidos completos de al menos dos cuerdas, incluso en piezas incompletas. Las sumas más repetidas son 2 y 15 (22 grupos cada una),6 (19),7 y 16 (18),3,5,18 y 70 (17). Son frecuencias de sumas registradas, no unidades administrativas. Entre estos grupos,1000 aparece 3 veces y 4000 una vez;2000 y 3000 no aparecen exactamente. La selección de grupos y la cobertura importan.

Además, sumar L1 puede contar resúmenes y detalles juntos: QU0131 suma 292175 porque contiene los dos lados de la cuenta 146087/146088. Redondearla a 292000 no autoriza interpretarla como 292 huarangas.

## Dos secciones semejantes

El módulo 26 busca cortes **entre grupos consecutivos**: al menos dos grupos y cuatro cuerdas a cada lado, ambas sumas al menos 100. No escoge subconjuntos arbitrarios ni une datos ausentes. La cohorte se fija por estructura y total≥200; el fallo de una suma lateral no excluye una ficha después de observarla.

Hay 13 fichas estructuralmente evaluables,7 protocolos multibloque. Un corte da igualdad exacta: QU0153,220/220. Otro se aproxima: QU0183,201/199. Al 5% o 10% de error simétrico son dos fichas. Con 4999 controles se esperan aproximadamente 1,95–2,58 al 5%, según el nulo. **No hay exceso significativo**.

Se repite la búsqueda de todos los cortes tras mezclar valores entre cuerdas, o grupos completos entre posiciones con igual número de cuerdas. Este último control conserva la elegibilidad estructural. La prueba tiene poca cobertura; no demuestra que nunca existieran secciones estatales/locales. Una igualdad tampoco las identifica.

## Redondear al millar: sí como hipótesis, sin ajustar los datos

El módulo 27 toma `D=1000×floor(T/1000+0,5)`, exige D≥1000 y prueba distancias máximas de 2/5/10%. ConservaT y cada parte. Busca al menos 60% de cantidades positivas exactamente alineadas con pasos de 1% o 0,25% de D, exigiendo al menos tres valores distintos.

Se evalúan 27 totales L1 y 811 grupos completos con al menos cuatro cantidades positivas, presentes en 203 quipus. Un quipu cuenta una sola vez por comparación, aunque tenga varios grupos.

Ejemplos con distancia≤5%:

| Pieza y bloque | Suma observada | Referencia tentativa | Diferencia respecto de referencia | Partes con porcentaje entero |
| --- | ---: | ---: | ---: | ---: |
| QU0168, grupo 1 |1000|1000|0%|4/4|
| QU0184, grupo 5 |4140|4000|3,5%|4/5|
| QU0493, grupo 1 |1010|1000|1%|5/5|
| QU0493, grupo 2 |7680|8000|4%|5/5|

QU0493 ilustra bien la consulta: sobre 1000, sus partes son 22/22/22/20/15%; sobre 8000,22/22/22/20/10%. Suman 101% y 96%, respectivamente. **No se completan ni recortan las diferencias**. Es una correspondencia descriptiva para inspección, sin prueba de una tasa o función histórica.

El control mezcla positivos entre unidades con igual número de valores y orden de magnitud de la mediana. Vuelve a calcular suma, millar cercano, distancia, diversidad y porcentajes en cada réplica. Con distancia≤5%, las coincidencias aparecen en 3 quipus frente a 1,34 esperados para porcentajes enteros: p cruda 0,1294. No supera la corrección. En los totales completos,17/27 unidades no tienen intercambio entre quipus en su estrato, lo que limita este control.

Se ajustan conjuntamente las 12 pruebas de mitades y 12 de redondeo: **0/24 sobreviven Holm; la menor p ajustada es 0,2256**. No se mezcla esta corrección con Holm-154 ni se declara confirmación fuera de muestra.

Finalmente, un barrido **descriptivo** encuentra particiones contiguas exactamente iguales dentro de bloques de 31 quipus, probando 2/3/4/5/6/8/10 tramos con al menos dos cuerdas por tramo. Esa exploración no tiene validación individual ni convierte particiones numéricas en estatal/local. Las igualdades usan la suma observada, nunca partes redondeadas para cerrar.

## Reproducir

```sh
python 3 -m unittest discover -s analisis -p 'test_26_27_*.py'
python 3 analisis/26_totales_y_mitades.py
python 3 analisis/27_millares_y_porcentajes.py --summary-dir recursos/equipo/notas/datos/consulta-millares
```

Protocolos: [26](../../../analisis/26_protocolo_totales_y_mitades.json), [27](../../../analisis/27_protocolo_millares.json). Ambos usan semilla fija y 4999 permutaciones. Los JSON con detalles e inventarios quedan en `/tmp/quipu-totales-mitades` y `/tmp/quipu-millares-porcentajes`. La exportación pública admite únicamente columnas agregadas; no copia cuerdas, inventarios ni SQLite. Se verificaron sin cambios los hashes del corpus.

Tablas públicas: [contrastes conjuntos](./datos/consulta-millares/contrastes_conjuntos_24.csv), [cobertura del redondeo](./datos/consulta-millares/27_cobertura_redondeo.csv), [referencias en millares](./datos/consulta-millares/26_referencias_millares.csv) y [primeras 20 frecuencias por ámbito](./datos/consulta-millares/frecuencias_primeras_20.csv). En los 27 totales L1 todos los conteos son 1; la tabla truncada no representa un ranking significativo.

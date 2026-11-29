# ¿Nuestros controles están dejando fuera parecidos útiles?

Auditoría del 29 de noviembre de 2026. Codex (OpenAI): revisión del código, investigación metodológica, implementación y ejecución del módulo 31, simulaciones y documentación; declarado por componente en el README.

**Sí hay restricciones que conviene revisar, pero los resultados no justifican quitar todos los controles.** Encontramos fragilidad en la divisibilidad exacta, pérdida potencial de cobertura por filtros de pieza completa y una diferencia real entre exigir evidencia confirmatoria y explorar candidatos. También comprobamos que las búsquedas recientes siguen sin ser concluyentes con un control de falsos descubrimientos menos restrictivo que Holm.

La consecuencia práctica es separar **integridad de los datos, grado de parecido y evidencia frente al azar**. Un dato inválido, un parecido parcial y una prueba no concluyente necesitan tratamientos distintos.

## 1. Qué control hace qué trabajo

| Control actual | Qué protege o define | Evaluación y política propuesta |
| --- | --- | --- |
| No convertir NULL ni cuerdas rotas en cero | Evita inventar cantidades y totales. | Mantener. Una cuerda desconocida impide afirmar la suma completa de su tramo. |
| Excluir artefactos de codificación auditados | Evita detectar estructura producida por la transcripción. | Mantener hasta resolver cada caso con evidencia; un ajuste estadístico no repara un dato erróneo. |
| Eliminar una pieza por daño/enlace fuera del tramo | Define una cohorte global conservadora. | Adecuado para comparar piezas completas; potencialmente excesivo para estudiar un tramo intacto. Añadir análisis secundario local, con su etiqueta y controles propios. |
| Exigir ≥12 cuerdas a toda pieza | Homogeneiza el universo del detector de género. | No es una condición necesaria para cualquier motivo pequeño. Separar elegibilidad por pregunta. |
| Cortar en límites de grupos registrados y no cruzar ausencias | Mantiene localización y evita escoger subconjuntos arbitrarios. | Conservar como búsqueda principal; otras segmentaciones requieren variantes declaradas y selección repetida en controles. |
| Diferencia de bloques ≤5/10 %, referencia a ≤5 %, reparto ≥60 % | Define una forma particular de parecido. | No es calidad del dato. Publicar los valores continuos y la sensibilidad a los umbrales. |
| Divisibilidad exacta para porcentajes sencillos | Reconoce una rejilla aritmética exacta. | Frágil para la pregunta de parecido aproximado. Complementar con distancia a la rejilla y calibrar tolerancias en controles. |
| Holm/FWER al 5 % | Limita falsos positivos de una familia de afirmaciones. | Conservar para afirmaciones fuertes; no usarlo para borrar candidatos o declarar inexistencia. |
| Candidato sin p ajustada pequeña → «descartado» | Mezcla evidencia insuficiente con refutación. | Corregir esa interpretación. Usar «candidato» o «no concluyente» según el estado del trabajo. |

## 2. Auditoría de la calidad: ¿se pierden tramos intactos?

Reconstruimos los filtros del cargador 21 sobre las **587 fichas** y verificamos que se recuperan exactamente las 331 de la cohorte principal. Los motivos se cuentan en el orden excluyente del cargador: una ficha con varios problemas aparece una sola vez.

| Motivo principal | Fichas | Con grupos locales completos evaluables para el 30 | Con estructura local de dos bloques evaluable |
| --- | ---: | ---: | ---: |
| Incluidas | 331 | — | — |
| Menos de 12 L1 | 108 | 29 | 4 |
| Más del 25 % de terminaciones rotas/no utilizables | 130 | 31 | 9 |
| Falta de enlace con Large | 7 | 0 | 0 |
| Artefacto | 11 | Excluidas | Excluidas |

Se mantuvo la exclusión de artefactos incluso cuando el motivo principal era otro. En las piezas restantes se conservaron como desconocidas las cuerdas rotas, sin enlace o sin valor. Los grupos incompletos siguieron siendo barreras.

**Hay 60 piezas excluidas con grupos locales evaluables y 13 con estructura local de bloques evaluable.** Es una pérdida de cobertura real para preguntas locales. Sin embargo, al aplicarles el indicador contextual del 30 **no aparecieron nuevos matches**. Ese resultado solo corresponde al indicador actual; no demuestra que carezcan de otros patrones.

No ampliamos silenciosamente la cohorte principal ni atribuimos significación a la cohorte secundaria. Sus conteos, criterios y cualquier candidato deben mantenerse separados hasta repetir sus controles.

## 3. Prueba de fragilidad: una unidad puede borrar un reparto

Construimos dos bloques sintéticos de 2 000, cuatro cantidades positivas por lado, más cuatro ceros conocidos fuera. La cuenta completa suma 4 000. Los porcentajes de los bloques son diferentes a los del ejemplo de Huánuco, pero todos caen exactamente en pasos de 0,5 %. Las sumas quedan lejos del mínimo de 1 000, para que la prueba no mida principalmente ese corte.

En cada escenario generamos 2 000 casos y ejecutamos la selección de bloques y referencia del módulo 30. Comparamos la rejilla exacta con un **diagnóstico aproximado** que permite una distancia de hasta 0,05 puntos porcentuales a la rejilla, manteniendo las demás puertas. No cambiamos el detector publicado ni declaramos validada esa tolerancia.

| Escenario sintético | Detectados con rejilla exacta | Detectados con diagnóstico aproximado |
| --- | ---: | ---: |
| Reparto exacto | 100 % | 100 % |
| Cada cantidad cambia aleatoriamente −1, 0 o +1 | **1,15 %** | **100 %** |
| Cada cantidad cambia hasta ±1 % y se redondea a entero | 0 % | 20,65 % |
| Cada cantidad cambia hasta ±5 % y se redondea a entero | 0 % | 0,15 % |
| Nulo sintético: dos repartos multinomiales de 2 000 en cuatro partes | 0 % | 0,15 % |

**El requisito de exactitud es muy sensible a diferencias pequeñas.** En el escenario de ±1 unidad pierde el 98,85 % de los repartos perturbados que construimos a partir del patrón. No es una tasa de falsos negativos del corpus: depende de ese generador y de considerar relevantes sus aproximaciones.

El diagnóstico suave reconoce más aproximaciones, pero también más ejemplos del nulo sintético. Con 3/2 000 en este último, el intervalo Wilson del 95 % es aproximadamente **0,051–0,440 %**. Con 0/2 000 no corresponde afirmar riesgo cero: el límite superior Wilson es aproximadamente 0,192 %. Son frecuencias bajo esos generadores, no probabilidades de que una pieza arqueológica sea falsa. Las distribuciones reales pueden producir muchos más parecidos y deben calibrarse con los controles del corpus.

Esta simulación tampoco demuestra errores de lectura en los datos oficiales. Una desviación puede ser una cantidad legítima de otro reparto. Lo que demuestra es que **parecido numérico aproximado y divisibilidad exacta son preguntas diferentes**.

También medimos la sensibilidad de los conteos reales, conservando el mismo par más equilibrado y la referencia contextual en pasos de 500. Para una rejilla de 0,5 %, variar el balance permitido entre **5/10/20 %** y la fracción mínima entre **50/60/75 %** mantiene un único caso: QU0168. Ocurre tanto con exactitud como con distancia de hasta 0,05 puntos porcentuales. Son 18 conteos descriptivos, añadidos después del diagnóstico; no nuevas pruebas confirmatorias. **En este alcance concreto, bajar el corte del 60 % no recupera más piezas.** Otras referencias, segmentaciones o tolerancias no quedan agotadas por este resultado.

## 4. ¿Holm es demasiado estricto para explorar?

Holm controla FWER: el riesgo de al menos un falso positivo dentro de una familia de pruebas, bajo los supuestos del procedimiento. Es una exigencia razonable para declarar una firma validada, pero puede dejar numerosos candidatos sin esa etiqueta.

FDR responde otra pregunta: controla la proporción esperada de falsos descubrimientos entre las hipótesis seleccionadas. Calculamos Benjamini–Hochberg (BH) y Benjamini–Yekutieli (BY). BH requiere independencia o determinadas dependencias positivas; no comprobamos esa condición en todos nuestros contrastes. BY admite dependencia arbitraria, siempre que las p marginales sean válidas. El [artículo de Benjamini y Yekutieli](https://www.math.tau.ac.il/~ybenja/MyPapers/benjamini_yekutieli_ANNSTAT2001.pdf) distingue ambos casos. Implementación utilizada: [SciPy, `false_discovery_control`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.false_discovery_control.html).

Recalculamos los mismos p-valores, sin modificar datos ni elegir solo una tolerancia favorable:

| Familia de pruebas | Sin ajuste, p ≤0,05 | Holm 5 % | BH 5 %, diagnóstico | BY 5 % |
| --- | ---: | ---: | ---: | ---: |
| 154 contrastes locales/estatales del 20/21 | 53 | **21** | 43 | **36** |
| 216 contrastes recientes del 26–30, incluidas ambas definiciones del 30 | 6 | **0** | **0** | **0** |

Con umbral del 10 %, los 154 dan 27 por Holm, 48 por BH y 37 por BY. Los 216 recientes siguen en cero con los tres ajustes.

**En la auditoría local/estatal sí existe evidencia adicional bajo un objetivo exploratorio de FDR.** Ejemplos que no cruzan Holm-154 pero sí BY-154 al 5 %:

| Motivo y condición | Observado / esperado | p cruda | Holm | BY |
| --- | --- | ---: | ---: | ---: |
| Trío igual + una cantidad mayor, exacto, nulo de agrupación, cohorte conservadora | 16 / 6,95 | 0,0004 | 0,0532 | 0,0138 |
| Pareja terminal, tolerancia 5 %, nulo de valores, todas limpias | 23 / 12,19 | 0,0010 | 0,1270 | 0,0279 |

Son **contrastes agregados**, no probabilidades de error de esas piezas ni nuevos géneros históricos. Los 15 contrastes adicionales por BY pertenecen a motivos y tolerancias correlacionados, principalmente tríos, trío+mayor y cierre; no son 15 descubrimientos independientes. Cambiar de objetivo después de ver los resultados es una relectura exploratoria, no validación nueva ni justificación para reemplazar retrospectivamente Holm.

En cambio, la falta de significación de los **bloques y repartos recientes no se explica solo por Holm**. Incluso BH/BY al 10 % deja ese bloque sin selecciones. Conviene conservar los ejemplos y mejorar la medición, sin declarar que ya se resolvió su especificidad.

BY tampoco repara un nulo inadecuado, una p inválida o la elección histórica de las hipótesis. Estos ajustes cubren sus familias declaradas; no toda la búsqueda del proyecto.

## 5. Nulos que no pueden responder la pregunta

El módulo 30 publica que el indicador «existe un grupo con reparto sencillo» es **invariante en las 203 piezas** bajo transporte de grupos completos compatibles. Eso es una propiedad del control: mover grupos intactos no destruye el patrón dentro de ellos. Observar p = 1 en ese control no refuta el reparto; indica que el control no puede contrastar su composición interna.

Mezclar valores dentro de la pieza responde otra pregunta. La mezcla entre unidades comparables del 27 aporta otra línea base. Cada nulo debe describirse por lo que rompe y lo que conserva; exigir que un patrón supere un control que lo mantiene por construcción no puede funcionar como criterio universal de descarte.

El nulo independiente del módulo 25, por su parte, no conserva el solapamiento entre trío y trío+mayor. Ya se había documentado esa limitación. Sus resultados de convergencia no validan una arquitectura conjunta, aunque una cola sea pequeña.

## 6. Qué probabilidades podemos comunicar

La [declaración de la American Statistical Association](https://www.amstat.org/asa/files/pdfs/p-valuestatement.pdf) explica que una p no mide la probabilidad de que la hipótesis sea cierta o falsa y que las conclusiones no deben depender solo de cruzar un umbral.

| Cantidad | Interpretación correcta | Interpretación que evitamos |
| --- | --- | --- |
| p cruda por permutación | Frecuencia de un resultado al menos tan extremo bajo ese control y con su selección repetida. | «Probabilidad de que el quipu sea un falso positivo». |
| p ajustada de Holm | Valor para decidir con control familiar de error. | «99 % de probabilidad de que el patrón sea falso» cuando vale 0,99. |
| Ajuste FDR/BY | Permite seleccionar un conjunto con control de FDR bajo sus supuestos. | «Cada coincidencia tiene 5 % de riesgo» o «en esta lista concreta habrá como máximo 5 % falsas». |
| Frecuencia de detección en simulación | Rendimiento bajo un generador sintético declarado. | Sensibilidad/especificidad histórica de nuestro detector. |
| Probabilidad posterior de pertenencia | Exigiría modelos de clases, verosimilitudes y supuestos previos verificables, con calibración externa. | Convertir p en `1−p` y llamarlo probabilidad de pertenencia. |

En QU0168, la condición contextual de pasos de 0,5 % con referencia en millares da p = 0,0406 al mezclar valores y 0,0566 al transportar grupos. Sus intervalos binomiales del 95 % para la **frecuencia Monte Carlo del control** son aproximadamente **3,51–4,62 %** y **5,02–6,32 %**. No son intervalos del riesgo de falsedad histórica. Las p corresponden al conteo agregado en 144 piezas; tampoco son p individuales corregidas de QU0168.

Usamos la corrección `(k+1)/(B+1)`, no `k/B` con posibles ceros; véase [Phipson y Smyth](https://gksmyth.github.io/pubs/PermPValuesPreprint.pdf). Con B = 4 999 el piso es 0,0002. Para una primera comparación Bonferroni de 216 pruebas al 5 % se necesita al menos B = 4 319 para que el piso permita cruzar el umbral. B = 1 999 no lo permite. Este problema ya motivó el refinamiento homogéneo del módulo 24; no se arregla interpretando cero excedencias como certeza.

Más permutaciones afinan el error Monte Carlo; no añaden piezas independientes ni reparan una definición de parecido. Tampoco se debe seguir simulando solo hasta obtener una p favorable.

## 7. Política propuesta para continuar

1. **Conservar la integridad por cuerda.** No imputar desconocidos; mantener artefactos fuera. La calidad local y la global deben mostrarse por separado.
2. **Guardar evidencia continua.** Balance, distancia de la referencia y fracciones próximas a la rejilla permanecen visibles aunque no lleguen a 60 % o a una p ajustada pequeña. Ya se exportan en el módulo 31.
3. **Distinguir estados.** Candidato observado, evidencia exploratoria, validado bajo controles, no concluyente y descartado por un motivo concreto. No confundir `NO` en un detector con refutación histórica.
4. **Usar dos objetivos explícitos.** Holm para las afirmaciones fuertes existentes; FDR/BY como análisis exploratorio complementario con su familia declarada. Mantener ambas cifras; no elegir el método por cuál produce más resultados.
5. **Validar una medición aproximada antes de reclasificar.** Calibrar distancia a la rejilla, segmentación, referencia y combinación completa en nulos que conserven sus dependencias. Mostrar qué cambia por cada decisión y no esconder las variantes negativas.
6. **Medir el rendimiento fuera del ajuste.** Una cohorte reservada o un corpus futuro aportaría validación independiente; las simulaciones actuales solo comprueban propiedades del programa. Agrupar por pieza/colección al separar datos evita tratar cuerdas dependientes como réplicas independientes.

La prioridad siguiente es el detector aproximado y su calibración conjunta, junto a la anatomía de los candidatos de H-017. La auditoría no reemplaza el Top 5, no modifica los resultados de H-016/H-017 ni convierte el diagnóstico suave en firma validada.

## Reproducción y archivos

```sh
python3 -m unittest discover -s analisis -p 'test_31_*.py'
python3 analisis/31_auditoria_checks.py
```

Se requiere el corpus oficial local y los CSV derivados públicos de 26–30; la tabla de 154 se lee desde H-016. El script usa SciPy, ya incluida en los requisitos del proyecto. No requiere los JSON privados de esas corridas. El [protocolo 31](../../../analisis/31_protocolo_auditoria_checks.json) distingue explícitamente los análisis secundarios y la simulación.

Salidas públicas derivadas: [comparación de métodos](./datos/auditoria-checks/31_metodos.csv), [todos los contrastes e intervalos Monte Carlo](./datos/auditoria-checks/31_contrastes.csv), [cobertura](./datos/auditoria-checks/31_cobertura.csv), [perfiles continuos](./datos/auditoria-checks/31_perfiles_continuos.csv), [sensibilidad de umbrales](./datos/auditoria-checks/31_sensibilidad_umbrales.csv), [candidatos secundarios](./datos/auditoria-checks/31_candidatos_secundarios.csv) y [simulación con intervalos](./datos/auditoria-checks/31_simulacion.csv). La tabla secundaria tiene cabecera pero no filas: no hubo coincidencias.

El detalle privado queda en `/tmp/quipu-auditoria-checks/31_auditoria_privada.json`; incluye las razones individuales de exclusión, sin exportarlas al público. Se guardan hashes del corpus y del protocolo. No se modifica ni redistribuye el corpus.

# Catálogo de parecidos al modelo: bloques, repartos y pistas localizadas

Consulta exploratoria del 29 de noviembre de 2026. Codex (OpenAI): implementación, ejecución, controles, anatomía descriptiva y documentación, declarado por componente en el README.

**Buscamos una manera semejante de organizar cantidades, aunque sus números y porcentajes sean distintos.** Esta búsqueda examina todos los pares de bloques contiguos entre grupos completos y conserva tanto candidatos como diferencias y resultados no concluyentes.

Se parte de 331 fichas conservadoras; 144 tienen estructura evaluable para esta pregunta. Hay 2 candidatos con al menos 60 % de cantidades próximas a una rejilla sencilla en cada lado. Son coincidencias descriptivas; la especificidad se evalúa por separado.

## Qué se observa

| Pieza | Bloque A | Bloque B | Referencia tentativa | Rejilla | Encajan en A | Encajan en B |
| --- | --- | --- | --- | --- | --- | --- |
| QU0120 | 223–237: **1 892** | 238–253: **2 032** | 4 000 común | 0.25 % | 14/15 | 15/16 |
| QU0168 | 1–4: **1 000** | 5–8: **1 000** | 1 000 por bloque | 1 % | 4/4 | 4/4 |

**QU0168:** dos bloques de 1 000/1 000. La ficha canónica usa una referencia de 1 000 para cada lado y pasos de 1 %. También equivale a pasos de 0,5 % respecto de 2 000 compartidos. Son dos expresiones de la misma propiedad, no dos evidencias independientes. El perfil H6 previamente encontrado en la pieza no se localiza dentro de estas ocho cuerdas.

**QU0120:** cuerdas 223–237 y 238–253, sumas de 1 892/2 032. Su suma observada es **3 924**; la referencia tentativa es **4 000**, con diferencia de 76, sin añadirla a los datos. En pasos de 0,25 %, la cercanía admite ±0,025 puntos porcentuales: equivale a ±1 unidad sobre esa referencia. Los porcentajes no necesitan repetir los de Huánuco.

En ese testigo de QU0120, **29 de 31 cantidades caen exactamente en la rejilla**. El caso aparece al ampliar los tramos y las referencias; no depende solo de aceptar una desviación pequeña.

![QU0120: bloques y reparto](./datos/busqueda-ampliada/figuras/QU0120.svg)

![QU0168: bloques y reparto](./datos/busqueda-ampliada/figuras/QU0168.svg)

## Las pistas deben tener coordenadas

En QU0120 aparece un trío semejante en las cuerdas **239–241**, dentro del segundo bloque. El perfil H6 aparece en las cuerdas **223–241**, en sentido inverso, con rho **0,886**: está dentro de la unión, pero **atraviesa el corte**. No identifica seis categorías locales contenidas exclusivamente en el segundo bloque. Los nombres de oficios y las funciones estatal/local no se atribuyen a esas cuerdas.

Para QU0168 el reparto está localizado, pero no aparece ninguno de los cuatro motivos adicionales dentro del testigo. Esto conserva la distinción entre una coincidencia en la misma pieza y una coincidencia en los mismos tramos.

| Pieza | Hueco en el corte | Máximo entre grupos del tramo | ¿Corte máximo único? | Cierre |
| --- | ---: | ---: | --- | --- |
| QU0120 | 1 cm | 3 cm | NO | No evaluable |
| QU0168 | 0.5 cm | 0.5 cm | NO | error 88.9 %; fuera del tramo |

El color está registrado en ambos testigos. En QU0120 hay cuatro patrones cromáticos en A y tres en B; sus dominantes son distintos. Las 31 cuerdas tienen giro S registrado; ese giro compartido no separa los bloques. Los amarres R/V no son evaluables en esos tramos. En QU0168 tampoco hay cobertura R/V o S/Z utilizable. Los códigos U de esas variables no se reinterpretan como el U de terminación.

No hay hijas L2 registradas y vinculadas a los padres de estos tramos en la edición consultada. Esto no demuestra ausencia física de subsidiarias. Los huecos, colores y construcción se inspeccionan descriptivamente; no añaden p-valores ni validación independiente.

## Qué aporta realmente la búsqueda ampliada

El módulo 30 elegía primero el par de sumas más iguales. El 32 comprueba **todos los inicios, cortes y finales** posibles entre grupos completos. Un par menos equilibrado puede tener un reparto mucho más claro: QU0120 ilustra esa posibilidad. No se exige duplicar tasas, cantidades ni un catálogo literal del modelo.

Hay 18 combinaciones: tres referencias (por bloque, ambos juntos o cuenta completa conocida), pasos de 1 000/500 y rejillas de 1/0,5/0,25 %. La referencia es el múltiplo más cercano y debe quedar a ≤5 % de la suma pertinente; no se prueban denominadores arbitrarios hasta encontrar uno favorable.

Cada lado suma al menos 1 000 y tiene cuatro cantidades positivas; la unión tiene tres cantidades distintas y la diferencia de sumas es ≤10 %. Las cuerdas desconocidas cortan el tramo; no se rellenan con cero. Un grupo entero no se puede partir en esta búsqueda.

Se optimiza primero la menor fracción próxima de ambos lados y, en empate, el menor residuo medio normalizado. Se conserva una familia numérica y otra que exige además algún motivo localizado: trío, trío+mayor, tres pares o perfil H6. Los motivos se recalculan en cada réplica y no se suman como votos independientes.

## Comparación con controles

La corrida final usa **39 999 réplicas por pieza y por nulo**. Un control mezcla valores conocidos y mantiene la máscara; el otro mueve grupos completos entre posiciones compatibles. Cada réplica repite toda la selección de tramos, referencias, rejillas y motivos.

| Pregunta ómnibus | Control | Observado | Esperado | p agregada | Holm-76 | BY-76 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| reparto | grupos_compatibles | 2 | 1.270 | 0.2741 | 1 | 1 |
| reparto | valores_cuerdas | 2 | 1.795 | 0.59395 | 1 | 1 |
| reparto_con_motivo_localizado | grupos_compatibles | 1 | 1.166 | 0.95442 | 1 | 1 |
| reparto_con_motivo_localizado | valores_cuerdas | 1 | 0.747 | 0.71298 | 1 | 1 |

Las p por pieza también incluyen elegir el mejor resultado entre todos los tramos y las 18 variantes. Después se ajustan entre las 144 piezas y ambas familias dentro de cada nulo: 288 pruebas.

| Pieza / familia | p búsqueda, valores | p búsqueda, grupos | Holm candidatos, valores / grupos | BY candidatos, valores / grupos |
| --- | ---: | ---: | --- | --- |
| QU0120 / reparto | 0.013025 | 0.41285 | 1 / 1 | 1 / 1 |
| QU0120 / reparto_con_motivo_localizado | 0.00655 | 0.28942 | 1 / 1 | 1 / 1 |
| QU0168 / reparto | 2.5e-05 | 0.00705 | 0.0072 / 1 | 0.04494 / 1 |

**QU0168 supera Holm frente a mezcla de valores** (p ajustada 0.0072; BY 0.04494). Frente al control que conserva grupos, las p ajustadas de ese caso son 1 y 1. Es respaldo estadístico parcial para la característica numérica bajo el primer nulo, no una firma administrativa corroborada por ambos controles.

En ese contraste no hubo réplicas que alcanzaran el óptimo observado: se usa `(0+1)/(B+1)`, nunca p = 0. BY queda cerca del umbral y en el piso Monte Carlo; no se presenta como una certeza ni como probabilidad de falsedad de la pieza. Se publica el valor junto a Holm y el segundo control.

**La lectura depende del control, y se publican ambos.** Una señal que aparece al mezclar cantidades pero se debilita al conservar grupos puede depender de la composición interna de esos grupos. No se elige el p más pequeño como veredicto ni se interpreta `1−p` como probabilidad de pertenencia histórica.

Los 76 contrastes agregados tienen Holm/BY conjuntos; se publica además Holm-292 con los 216 recientes anteriores. Esto cubre las familias declaradas, no toda la elección histórica de hipótesis del proyecto. Las pruebas son exploratorias y los motivos están correlacionados.

El piloto de 4 999 réplicas se conserva en `/tmp/quipu-busqueda-ampliada-piloto/`. Su piso de p impedía cruzar el primer umbral individual Holm-288 y BY-288. Se fijó después B = 39 999 para **todas las piezas y ambos controles**, sin cambiar hipótesis ni detenerse al obtener un resultado favorable. La enmienda y las semillas independientes de concurrencia están declaradas en el protocolo.

## Sensibilidad y casos parciales

| Familia | Balance permitido | Cobertura ≥50 % | ≥60 % | ≥75 % |
| --- | --- | ---: | ---: | ---: |
| reparto | 5 % | 3 | 2 | 2 |
| reparto | 10 % | 3 | 2 | 2 |
| reparto | 20 % | 4 | 3 | 3 |
| reparto_con_motivo_localizado | 5 % | 1 | 1 | 1 |
| reparto_con_motivo_localizado | 10 % | 1 | 1 | 1 |
| reparto_con_motivo_localizado | 20 % | 2 | 2 | 2 |

Los casos adicionales se conservan con su condición, sin atribuirles las p de la búsqueda principal:

| Pieza / familia | Balance permitido | Cobertura menor | Sumas |
| --- | --- | ---: | --- |
| QU0161 / reparto | 5 % | 50.0 % | 6 354 / 6 444 |
| QU0184 / reparto | 20 % | 100.0 % | 4 140 / 3 560 |
| QU0184 / reparto_con_motivo_localizado | 20 % | 100.0 % | 4 140 / 3 560 |

**QU0184, exploración con balance ≤20 %:** la diferencia real de las sumas es 15.06 %. Se conserva este testigo sin atribuirle las p de la variante primaria de balance ≤10 %. No se descarta por quedar fuera de ese corte.

![QU0184: sensibilidad de balance](./datos/busqueda-ampliada/figuras/QU0184_sensibilidad.svg)

Son conteos descriptivos, sin p nuevas ni selección posterior de una variante ganadora. Las tablas conservan también QU0184, QU0109, QU0552 y QU0150 como comparaciones: los parecidos parciales permanecen visibles aunque no crucen el 60 %. No se modifica el Top 5 anterior.

La revisión secundaria tiene 13 piezas excluidas globalmente con estructura local evaluable y 0 candidatos. Se mantuvieron exclusión de artefactos e integridad por cuerda. La cohorte secundaria no se mezcla con las p principales.

## ¿Mejoró la detección de aproximaciones?

Se repitieron los mismos generadores y 2 000 casos por escenario de la auditoría 31. Son propiedades del programa bajo esos generadores; no sensibilidad/especificidad arqueológica.

| Escenario | Exacta anterior | Ampliada actual |
| --- | ---: | ---: |
| Reparto exacto | 100.00 % | 100.00 % |
| Cambios de −1/0/+1 unidad | 1.15 % | 100.00 % |
| Cambios hasta ±1 % | 0.00 % | 20.70 % |
| Cambios hasta ±5 % | 0.00 % | 0.90 % |
| Nulo multinomial sintético | 0.00 % | 0.50 % |

La ampliación recupera aproximaciones y también admite más casos del nulo sintético. Los controles completos del corpus siguen siendo necesarios; estos porcentajes no son probabilidades de error de QU0120 o QU0168.

## Resultado y límites

El resultado es un catálogo verificable de **dos maneras de parecerse al modelo**: reparto numérico localizado en QU0168 y reparto con motivos adicionales localizados en QU0120. Ni su aritmética ni los colores permiten atribuirles estatal/local. El perfil H6 que atraviesa el corte y los huecos no excepcionales son límites concretos, no detalles ocultos.

La búsqueda completa aquí significa completa entre fronteras de grupos registrados, con las 18 referencias/rejillas declaradas. No agota cortes dentro de grupos, otras escalas mínimas, referencia externa desconocida ni todas las formas administrativas posibles. Una cuenta puede mezclar resúmenes y detalles; sumar L1 no demuestra población.

## Reproducción

```sh
python3 -m unittest discover -s analisis -p 'test_3[23]_*.py'
python3 analisis/32_busqueda_ampliada.py --workers 4 --summary-dir recursos/equipo/notas/datos/busqueda-ampliada
python3 analisis/33_catalogo_compatibilidad.py
```

`--workers 1` reduce concurrencia; `--chunk` limita el lote de réplicas. Las semillas por pieza/nulo hacen que los resultados no dependan del orden de los hilos. Se requieren el corpus oficial local y los CSV públicos recientes para Holm-292; no los JSON privados anteriores al 32. Los hashes del corpus y del protocolo se verifican antes de generar el catálogo.

Fuentes: [protocolo 32](../../../analisis/32_protocolo_busqueda_ampliada.json), [protocolo 33](../../../analisis/33_protocolo_catalogo.json), [contrastes](./datos/busqueda-ampliada/32_contrastes.csv), [perfiles de todas las piezas evaluables](./datos/busqueda-ampliada/32_perfiles.csv), [testigos por variante](./datos/busqueda-ampliada/32_testigos.csv), [catálogo](./datos/busqueda-ampliada/33_catalogo.csv), [motivos localizados](./datos/busqueda-ampliada/33_motivos_localizados.csv), [construcción y cobertura](./datos/busqueda-ampliada/33_construccion.csv), [sensibilidad](./datos/busqueda-ampliada/33_sensibilidad.csv), [testigos de sensibilidad](./datos/busqueda-ampliada/33_sensibilidad_testigos.csv), [cohorte secundaria](./datos/busqueda-ampliada/33_cohorte_secundaria.csv) y [simulación](./datos/busqueda-ampliada/33_simulacion.csv).

Se publican solo resultados derivados y esquemas agregados. Los inventarios del corpus no se exportan. Detalles privados en `/tmp/quipu-busqueda-ampliada/` y `/tmp/quipu-catalogo-compatibilidad/`.

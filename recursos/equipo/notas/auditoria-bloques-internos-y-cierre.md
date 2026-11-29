# Dos bloques internos semejantes y una posible pareja final

Consulta exploratoria del 29 de noviembre de 2026. Uso de IA: Codex (OpenAI), implementación y ejecución del módulo 28, pruebas y documentación, declarado por componente en el README. Se buscan estructuras numéricas; **no se asignan funciones estatales/locales**.

## La pregunta y el cambio de alcance

La [consulta anterior](./auditoria-totales-millares-y-mitades.md) dividía la cuenta L1 completa. Aquí buscamos **dos bloques internos adyacentes**: todo inicio, corte y final entre grupos registrados completos. No se exige que el resto de la pieza tenga valores disponibles.

Cada bloque debe contener al menos cuatro cuerdas y un grupo registrado. Probamos sumas mínimas de **500 / 1 000 / 2 000** por bloque y error simétrico de **0 / 5 / 10 %**, con `2|A−B|/(A+B)`. Un grupo incompleto o inválido corta el tramo; no se unen los lados de un valor ausente ni se seleccionan subconjuntos arbitrarios.

Esto aumenta la cobertura estructural de **13 a 144 fichas**, dentro de las mismas 331 conservadas por el módulo 21. Hay 69 protocolos multibloque entre esas 144. Los denominadores se fijan por grupos, máscaras y número de cuerdas; no implican que todas las fichas alcancen cada mínimo numérico.

## Sí aparecen bloques grandes y parecidos

Ejemplos descriptivos con mínimo 1 000 por lado:

| Ficha | Cuerdas del bloque A | Suma A | Cuerdas del bloque B | Suma B | Error simétrico |
| --- | --- | ---: | --- | ---: | ---: |
| QU0168 | 1–4 | 1 000 | 5–8 | 1 000 | 0 % |
| QU0161 | 16–19 | 6 330 | 20–23 | 6 330 | 0 % |
| QU0343 | 52–72 | 2 424 | 73–87 | 2 433 | 0,37 % |
| QU0389 | 10–20 | 2 969 | 21–26 | 2 951 | 0,61 % |
| QU0131 | 1–8 | 146 087 | 9–32 | 146 088 | 0,00068 % |

El último es el balance clásico de Ascher ya recuperado en H-008: funciona como control conocido, no como descubrimiento histórico nuevo. Las repeticiones numéricas y las cuerdas-resumen de otros ejemplos también deben cotejarse con H-009/H-012. Una igualdad puede describir copias o totalizaciones, sin distinguir dos ámbitos administrativos.

En el conjunto, **17/144** fichas presentan dos bloques de al menos 1 000 con error ≤5 %. Al repetir toda la búsqueda en 4 999 controles se esperan **17,56** con valores mezclados o **16,09** transportando grupos compatibles. Encontrar un ejemplo no demuestra que la regularidad sea excepcional.

La condición de igualdad exacta con mínimo 500 da 4 fichas frente a 0,71 esperadas al mezclar valores: p cruda 0,0038. Es sugestiva en ese contraste, pero no supera la corrección de las 108 pruebas primarias (Holm 0,4104). Se conservan todas las condiciones, no solo la mejor.

## La pareja final: tres afirmaciones distintas

1. **Coexistencia:** los bloques están en algún lugar anterior a las dos últimas cuerdas, que forman una pareja semejante. Las cuerdas de cierre no se incluyen dentro de los bloques.
2. **Adyacencia:** el segundo bloque termina exactamente antes de la pareja final.
3. **Arquitectura proporcional:** además de la adyacencia, ambos bloques se aproximan a tres veces el valor de cada cuerda de cierre: el ideal 1 500 / 1 500 / 500 / 500, a cualquier escala.

La coexistencia se añadió como extensión exploratoria después de inspeccionar la primera corrida, para separarla de la adyacencia. Se verificó que los 108 contrastes primarios quedaran idénticos. Los 36 adicionales se corrigen junto con ellos mediante **Holm-144**, conservando también Holm-108. No se usa la extensión para sustituir los resultados negativos de las otras dos estructuras.

| Pregunta | Cobertura estructural | Con mínimo 1 000, tolerancia 5 % | Tolerancia 10 % |
| --- | ---: | ---: | ---: |
| Dos bloques internos | 144 | 17 | 25 |
| Bloques separados de una pareja final, en la misma ficha | 80 | 1 | 3 |
| Bloques pegados a la pareja final | 44 | 0 | 0 |
| Arquitectura proporcional 3:3:1:1 | 44 | 0 | 0 |

En los 26 protocolos multibloque evaluables para las dos estructuras de adyacencia tampoco aparecen coincidencias. Los cortes se hacen entre grupos; solo se permite recortar un grupo en el límite fijado de antemano por las dos últimas cuerdas. El extremo es el final del orden registrado, sin escoger después una pareja interior u otra orientación.

Los tres candidatos de coexistencia al 10 % son:

| Ficha | Bloques internos, sin incluir el cierre | Pareja final | Alcance |
| --- | --- | --- | --- |
| QU0109 | 4 196 / 4 050 (cuerdas 4–15 / 16–24) | 105 / 107 (47–48) | Ambas diferencias cumplen 5 %; los bloques no están pegados al cierre. |
| QU0150 | 1 783 / 1 875 (1–14 / 15–28) | 183 / 183 (34–35) | El error de bloques es 5,03 %: entra al 10 %, no al 5 %. |
| QU0164 | 2 550 / 2 533 (7–19 / 20–34) | 26 / 28 | La pareja difiere 7,41 %; entra al 10 %. |

Estos ejemplos no siguen por sí solos la proporción 3:3:1:1 ni identifican la función del cierre. En los controles, la coexistencia al 10 % se espera en 0,99 fichas al mezclar valores o 3,37 al transportar grupos: los 3 casos observados no superan la corrección.

## Qué podemos concluir

**La hipótesis encuentra tramos concretos que se pueden inspeccionar.** No hay todavía una señal conjunta que permita reconocer estatal/local: 0 de los 144 contrastes supera Holm-144; su menor p ajustada es 0,5472. Si se incluyen los 24 contrastes de las consultas 26/27, tampoco hay positivos (Holm-168 mínimo 0,6384).

Muchos indicadores no cambian en las réplicas de grupos compatibles: esto limita la información que aporta ese control, y se publica por condición. La baja cobertura de cierres completos, los posibles resúmenes sumados junto al detalle y la falta de etiquetas históricas impiden convertir un resultado no concluyente en prueba de inexistencia. Tampoco se han agotado cortes dentro de los grupos registrados.

## Reproducibilidad y evidencia

```sh
python3 -m unittest discover -s analisis -p 'test_28_*.py'
python3 analisis/28_bloques_contiguos_y_cierre.py --summary-dir recursos/equipo/notas/datos/bloques-contiguos
```

Se ejecutan 4 999 permutaciones por nulo, con semilla fija. Los controles conservan el inventario y las máscaras, repiten la selección de inicio/corte/final y cuentan cada ficha una vez. Los grupos solo se transportan entre posiciones con igual tamaño y máscara de disponibilidad. No se modifican ni redondean cantidades.

Las pruebas comparan el buscador optimizado con enumeración exhaustiva, comprueban barreras por ausencias, conservación de los inventarios y separación entre bloques y cierre. También verifican que el perfil literal 1 500 / 1 380 / 500 / 500 entre al 10 %, sin completar los 120 faltantes.

El [protocolo](../../../analisis/28_protocolo_bloques_contiguos.json) incluye la extensión y sus límites. Los detalles quedan en `/tmp/quipu-bloques-contiguos/28_detalle_privado.json`. Solo se publican [contrastes agregados](./datos/bloques-contiguos/28_contrastes.csv), [cobertura](./datos/bloques-contiguos/28_cobertura.csv) y [síntesis de tramos descriptivos](./datos/bloques-contiguos/28_ejemplos_descriptivos.csv), sin inventarios de cuerdas ni bases originales.

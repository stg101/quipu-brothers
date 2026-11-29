# Clusters, vecinos y similares por categorías: resultados ejecutados

Codex (OpenAI), 29 de noviembre de 2026: implementación, ejecución, pruebas y documentación declaradas por componente. Resultados exploratorios con fuentes, cobertura y límites explícitos.

**Se ejecutaron ambas líneas.** Los 576 vectores generan 571 representantes de piezas distintas; 292 tienen cobertura compartida suficiente para el clustering. La búsqueda por categorías aprovecha ventanas conocidas de las 576 fichas, incluso fuera de la cohorte conservadora anterior.

El clustering pregunta qué combinaciones de rasgos reúnen piezas parecidas. Los vecinos preguntan qué perfiles se acercan entre sí o a las dos representaciones de Huánuco. Las categorías preguntan dónde aparece una relación numérica asociada al ejemplo. Ninguna de esas operaciones asigna por sí sola oficios ni funciones estatales/locales.

## Agrupaciones del corpus

| Vista | Resultado principal | Separación silhouette | Estabilidad media ARI | p selección ajustada, Holm-2 |
| --- | --- | ---: | ---: | ---: |
| estructura | Ninguna partición cumple mínimo8 por grupo | NE | 0.000 | 1 |
| con_construccion | 2 grupos (average) | 0.376322831739241 | 0.679 | 0.012 |

Sin construcción, el corte de tamaño descartaba grupos de 6–7. Se conserva también la partición **exploratoria de 2 grupos**, con mínimo 6, silhouette 0.434 y estabilidad ARI 0.611. No se sustituyó la prueba principal ni se le atribuyó una p nueva después de quitar el corte.

![Estructura sin construcción](./datos/clusters-y-similares/36_clusters.svg)

Al añadir R/V y TWIST en la misma cohorte, la partición seleccionada tiene estos perfiles:

| Grupo | Piezas | Representante por distancias disponibles | Mediana múltiplos de10 | Mediana pares semejantes |
| --- | ---: | --- | ---: | ---: |
| 1 | 270 | QU0152 | 18.2 % | 13.3 % |
| 2 | 22 | QU0168 | 92.4 % | 40.0 % |

El grupo menor contiene **QU0051, QU0078, QU0111, QU0122, QU0161, QU0168, QU0172, QU0184, QU0212, QU0219, QU0228, QU0269, QU0375, QU0418, QU0442, QU0449, QU0450, QU0493, QU0505, QU0506, QU0510, QU0514**. Sus series de registro son {'AS': 10, 'UR': 12}; no es exclusivamente una serie, pero esto no elimina sesgos de colección, documentación o contexto. Los nombres de museos se conservan como metadatos de registro, sin asumir que variantes textuales sean instituciones independientes.

El contraste nulo permuta familias completas de rasgos dentro de estratos con la misma disponibilidad. Mantiene máscaras y dependencias internas de cada familia y vuelve a elegir método/K. El resultado con construcción indica organización entre estas familias de medidas bajo ese control; **no demuestra géneros administrativos naturales**.

La estabilidad varía entre submuestras. R/V y TWIST son rasgos constructivos distintos de la dirección de los nudos. Un representante central puede tener campos desconocidos: no es automáticamente el ejemplar más completo del grupo.

![Vista con construcción](./datos/clusters-y-similares/36_clusters_con_construccion.svg)

![Rasgos que distinguen los grupos](./datos/clusters-y-similares/36_perfiles.svg)

Las barras comparan medianas de características observadas; no son porcentajes de pertenencia a un género. La cobertura por pieza se conserva en los vectores.

En una revisión descriptiva de las mismas **202 piezas con ambos campos constructivos observados**, las particiones con/sin construcción tienen ARI 0.724. Se publica como sensibilidad, sin p nueva.

Asociación diagnóstica de las etiquetas de `estructura` con patrones de datos faltantes: silhouette sobre máscaras 0.000, p de permutación 1.000. No cruzar un corte no demuestra ausencia de sesgo.
Asociación diagnóstica de las etiquetas de `con_construccion` con patrones de datos faltantes: silhouette sobre máscaras 0.064, p de permutación 0.065. No cruzar un corte no demuestra ausencia de sesgo.

Los dibujos son proyecciones PCoA de una distancia no necesariamente euclídea, no PCA de las variables ni evidencia de separación por sí solos. En la vista estructural, los dos ejes representan solo el 32,0 % de la masa positiva y la masa de autovalores negativos es 32,6 % del total absoluto: hay distorsión importante. El clustering usa la distancia completa; las barras ayudan a interpretar los rasgos originales.

## Vecinos y comparación posterior con el modelo

Se excluye el modelo del ajuste, de elegir K y de los controles de selección. Después se calculan vecinos de la versión base de 23 servicios y de la versión digital ampliada de 26 L1. Su geometría ilustrativa y R/V/TWIST desconocidos no se convierten en medidas físicas.

| Referencia | Vecino combinado | Distancia descriptiva | Rasgos compartidos | Familias compartidas |
| --- | --- | ---: | ---: | ---: |
| MODELO_base23 | QU0151 | 0.0853 | 8 | 4 |
| MODELO_base23 | QU0391 | 0.1113 | 7 | 4 |
| MODELO_base23 | QU0184 | 0.1133 | 9 | 5 |
| MODELO_base23 | QU0510 | 0.1171 | 8 | 4 |
| MODELO_base23 | QU0259 | 0.1203 | 9 | 5 |
| MODELO_csv26 | QU0151 | 0.0793 | 8 | 4 |
| MODELO_csv26 | QU0391 | 0.1068 | 7 | 4 |
| MODELO_csv26 | QU0184 | 0.1131 | 9 | 5 |
| MODELO_csv26 | QU0510 | 0.1188 | 8 | 4 |
| MODELO_csv26 | QU0029 | 0.1236 | 9 | 5 |

**Estas distancias no son probabilidades de pertenencia ni un nuevo Top 5 validado.** El ranking depende de los rasgos compartidos; dos piezas pueden coincidir en los observados y diferir en partes desconocidas. Se publican contribuciones por característica, empates y cobertura.

Entre los vecinos de piezas ya investigadas:

| Pieza consultada | Vecinos combinados más próximos |
| --- | --- |
| QU0168 | QU0161 (0.061), QU0035 (0.071), QU0120 (0.074) |
| QU0120 | QU0161 (0.038), QU0191 (0.068), QU0168 (0.074) |
| QU0184 | QU0375 (0.060), QU0486 (0.081), QU0111 (0.088) |
| QU0552 | QU0339 (0.074), QU0052 (0.074), QU0469 (0.083) |

También se ejecutan vistas numérica, color, construcción, jerarquía y geometría. Si el modelo o una pieza carece de cobertura compartida, esa vista queda sin vecinos: no se rellena con cero. Un vecino en una sola medida de geometría es una semejanza escalar, con posibles empates, no una coincidencia global.

Los vecinos se buscan entre representantes de las 571 piezas, incluidos registros parciales fuera del clustering. La asignación del modelo a un grupo usa solo la cohorte comparable de 292; por eso su vecino para asignación de grupo puede ser distinto del primero del ranking completo.

## Similares por categorías del modelo

Se ejecutó la búsqueda con máscaras numéricas por cuerda, conservando ventanas intactas dentro de grupos incompletos. Los resúmenes cuentan q distintos, no las fichas duplicadas como piezas independientes. Se conserva el error continuo y márgenes exacto/10/20 %.

| Analogía de la referencia | Patrón operativo | Piezas evaluables | Exactas | Dentro10 % | Dentro20 % |
| --- | --- | ---: | ---: | ---: | ---: |
| extractores | extractores_2_1_repetido | 242 | 0 | 1 | 9 |
| extractores | extractores_relacion_repetida | 242 | 3 | 38 | 55 |
| tejedores | tejedores_10_1 | 395 | 11 | 80 | 119 |
| pastores_proxy | hija_sobre_padre_1_6 | 285 | 27 | 86 | 119 |
| productores | productores_tres_iguales_uno_mayor | 242 | 19 | 38 | 59 |
| artesanos | artesanos_tres_iguales | 313 | 41 | 77 | 116 |
| cazadores | singleton_sin_firma | 0 | 0 | 0 | 0 |
| estatal | estatal_tres_pares | 198 | 1 | 6 | 19 |
| estatal | estatal_tres_pares_ordenados | 198 | 0 | 2 | 10 |
| cierre | pareja_extremo | 205 | 24 | 51 | 68 |

Los porcentajes de tolerancia no son probabilidades de error. Cada patrón conserva su métrica: dispersión relativa de cantidades normalizadas para motivos locales y error simétrico para pares. No se suman los diferentes patrones como votos independientes.

Los hallazgos son **analogías numéricas descriptivas**, no identificaciones de extractores, tejedores u otros oficios. El proxy pastoral necesita un vínculo padre–hija; el CSV del modelo no registra esa hija en la categoría pastoral. Cazadores, como valor aislado, no tiene una firma identificable y no se fabrica una lista.

La nueva cohorte y las ventanas parciales no heredan p de la auditoría20/21. Buscar muchos tramos puede producir coincidencias. Los controles anteriores y sus negativos se conservan; este exportador no añade validación individual ni demuestra la cadena ordenada de seis roles locales.

Ejemplos para inspección, con errores y coordenadas en las tablas:

| Patrón | Primeros ejemplos descriptivos |
| --- | --- |
| extractores_2_1_repetido | QU0168 (1–4, error 0.0938), QU0453 (18–21, error 0.13), QU0527 (20–23, error 0.164) |
| extractores_relacion_repetida | QU0138 (4–7, error 0), QU0233 (316–319, error 0), QU0446 (40–43, error 0) |
| tejedores_10_1 | QU0094 (275–276, error 0), QU0308 (122–123, error 0), QU0187 (81–82, error 0) |
| hija_sobre_padre_1_6 | QU0333 (80–80, error 0), QU0240 (92–92, error 0), QU0342 (134–134, error 0) |
| productores_tres_iguales_uno_mayor | QU0333 (36–39, error 0), QU0492 (37–40, error 0), QU0138 (67–70, error 0) |
| artesanos_tres_iguales | QU0502 (4–6, error 0), QU0094 (237–239, error 0), QU0333 (25–27, error 0) |
| estatal_tres_pares | QU0450 (7–12, error 0), QU0413 (348–353, error 0.0526), QU0184 (6–11, error 0.0779) |
| estatal_tres_pares_ordenados | QU0413 (348–353, error 0.0526), QU0184 (6–11, error 0.0779), QU0453 (743–748, error 0.105) |
| pareja_extremo | QU0018 (8–9, error 0), QU0093 (2–3, error 0), QU0116 (11–12, error 0) |

Muchos errores exactos empatan: aparecer primero en la tabla no significa ser el único o el más representativo. Se publica el número de empates. Para el proxy L1–L2, las coordenadas principales señalan el padre y `child_order` indica la hija.

## Qué está terminado y qué no afirma este resultado

Están ejecutados el clustering, sus controles y sensibilidades, la búsqueda de vecinos por familias y la búsqueda de motivos por categorías sobre datos parciales. No se ha demostrado un diccionario ocupacional, una tipología histórica definitiva ni la secuencia administrativa completa; esos límites permanecen en la [auditoría integral](./cobertura-integral-del-modelo.md).

## Reproducción y archivos

```sh
python3 analisis/35_vectores_parciales.py
python3 analisis/36_clusters_y_vecinos.py
python3 analisis/37_similares_por_categorias.py
python3 -m unittest discover -s analisis -p 'test_3[67]_*.py'
```

Semilla36 fija, 499 nulos de selección por vista, 30 submuestras y 199 mezclas de etiquetas para el diagnóstico de máscaras. Rango K=2..8, average/complete; sin Ward sobre estas distancias. La cohorte se elige solo por cobertura, no por cercanía al modelo. Los registros alternativos y exclusiones de comparabilidad se documentan, no se convierten en negativos de género.

Fuentes: [protocolo36](../../../analisis/36_protocolo_clusters.json), [ejecución y hashes](./datos/clusters-y-similares/36_ejecucion.json), [resumen](./datos/clusters-y-similares/36_resumen.csv), [grid completo](./datos/clusters-y-similares/36_grid.csv), [miembros](./datos/clusters-y-similares/36_miembros.csv), [perfiles](./datos/clusters-y-similares/36_perfiles.csv), [sensibilidad](./datos/clusters-y-similares/36_sensibilidad.csv), [vecinos](./datos/clusters-y-similares/36_vecinos.csv), [contribuciones](./datos/clusters-y-similares/36_contribuciones_vecinos.csv), [selección de registros](./datos/clusters-y-similares/36_seleccion.csv), [resumen de categorías](./datos/clusters-y-similares/37_resumen.csv), [todos los candidatos y no evaluables](./datos/clusters-y-similares/37_categorias.csv) y [ejemplos](./datos/clusters-y-similares/37_ejemplos.csv).

Solo se publican resultados derivados. El corpus permanece en solo lectura; no se exportan sus inventarios de cuerdas. Detalle completo del clustering en `/tmp/quipu-clusters36/36_clusters_privados.json`.

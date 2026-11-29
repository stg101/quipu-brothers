# Cobertura integral del modelo: qué probamos y qué falta

Revisión del 29 de noviembre de 2026. Se leyó **todo** `Algoritmo Detalle.md`, secciones 1–5 y seis preguntas añadidas por el usuario, y se contrastó con las definiciones implementadas en 01–34. Codex (OpenAI): revisión de código y documentación; declarado por componente. La fuente oficial no fue modificada por el agente.

**Hay buena cobertura de motivos individuales y aritmética, pero no un detector completo de la organización propuesta por el documento.** La prioridad local de la pregunta 6 complementa el resto del texto; no elimina el bloque estatal, la geometría, los colores, las actualizaciones o el cierre como líneas de investigación.

Esta nota amplía la matriz anterior de H-016. «Probado» no significa confirmado; «pendiente» no significa que no exista el patrón; «no identificable» significa que el indicador necesita información que los números por sí solos no proporcionan.

## Matriz de todo el documento

| ID | Característica de la referencia | Cobertura real | Estado / qué falta |
| --- | --- | --- | --- |
| I01 | Referencia de planificación y porcentajes sencillos | 02/16 y 26–32: cuotas redondas, referencias de millares/medios millares, rejillas y tolerancias. 22 separa 4 000/3 880/4 028. | **Probado.** No equivale a demostrar población ni exige porcentajes idénticos. |
| I02 | Dos grandes bloques numéricos | 26: cuentas completas; 28/32: todos los tramos entre grupos completos; 33: sensibilidad. | **Probado** para las segmentaciones declaradas, no todos los cortes dentro de grupos. |
| I03 | Tres pares estatales semejantes y distintos entre sí | 21/24 y motivo localizado del 32. | **Probado**, con tolerancias. No identifica obras, panacas o guarniciones. |
| I04 | Orden relativo de las tres magnitudes estatales | El 21 exige pares de magnitudes distintas, pero no el patrón ordinal de las medias 400/150/200. | **Descriptor 35 y búsqueda descriptiva 37 ejecutados, pendiente de validación.** Mayor–menor–intermedio o reversa; falta contraste y orientación global coherente. |
| I05 | Extractores: razones repetidas y patrón 2:1 | 20: `[2,1,2,1]` y razón libre repetida, exactos y aproximados. | **Probado, sin exceso corregido** en los contrastes publicados. No hay que tratarlo como nunca buscado. |
| I06 | Tejedores: dominante/subordinado y 10:1 | 20: razón exacta/aproximada y dominio ≥2. | **Probado, sin exceso corregido.** Un resultado negativo de la razón no refuta cualquier ejecución local. |
| I07 | Pastores: valor principal y variantes subsidiarias | 20: proxy hija/padre 1:6 y subsidiaria pequeña; 15/19/33: relaciones padre–hijas; 22 audita la referencia. | **Parcial.** El CSV del modelo no registra hija en esa categoría; no identifica pastores ni una actualización estacional. |
| I08 | Productores: trío semejante y una cantidad mayor | 20/24; localización en 32/33. | **Probado**, con evidencia agregada en condiciones publicadas. Semántica ocupacional no identificada. |
| I09 | Cazadores: una cuerda, colocada entre productores y artesanos | H6 incluye la suma relativa 40; no hay firma aislada escala-invariante de «cazadores». | **No identificable aisladamente.** Su posición en una cadena de relaciones aún es una hipótesis pendiente. |
| I10 | Artesanos: tres cantidades semejantes | 20/24; localización en 32/33. | **Probado**, con evidencia agregada. Un trío no basta para asignar el oficio. |
| I11 | Seis categorías locales en un orden estable | 01/14 comparan perfiles de seis magnitudes; 20 separa motivos; 32 combina reparto con algún motivo dentro del tramo. | **Parcial.** Falta contrastar una cadena ordenada de relaciones locales con cantidades variables. H6 no identifica las categorías. |
| I12 | Cierre dual semejante, sin exigir 500/500 | 21 prueba ambos extremos; 28 combina cierre y bloques; 34 lo muestra con geometría en testigos. | **Probado** en versiones declaradas. El 34 usa solo el final registrado y no resuelve orientación global. |
| I13 | Jerarquía de huecos y división macro/local | 21 parte de mayores huecos reales, pero exige pieza completa y máximos únicos; 33/34 inspeccionan geometría local de testigos numéricos. | **Parcial.** Falta una búsqueda local guiada primero por geometría, con cobertura y sensibilidad a empates, en piezas parcialmente legibles. |
| I14 | Bicolores/moteados en parejas complementarias | 25 prueba `:`/`-` en pares y extremos. | **Probado.** No hubo enriquecimiento; en terminales hubo señal opuesta. No debe borrarse ese resultado para hacer encajar el modelo. |
| I15 | Dos colores relativos, alternancia y delimitación de categorías | 01 segmenta también por corridas de color; 14 estudia economía cromática; 19 prueba ABAB intragrupo. | **Parcial.** Falta unir segmentación cromática y cadena local sin exigir las mismas seis sumas. ABAB genérico no demuestra seis categorías. |
| I16 | Actualizaciones como colgantes añadidas o subsidiarias | 05/15/19 estudian hijas y sumas; 22 separa versiones; 33 inspecciona los testigos. | **Parcial.** No hay detector de una estructura base con inserciones/ajustes explicados y penalizados. No se pueden quitar cifras incómodas para forzar cierre. |
| I17 | Orden de lectura coherente en ambos sentidos | 14 compara H6 directo/inverso; 20 acepta inversiones de ciertos motivos; 21 evalúa ambos extremos. | **Parcial.** Falta que la misma orientación ordene conjuntamente estatal, cadena local y cierre; inversiones independientes no garantizan coherencia global. |
| I18 | Arquitectura conjunta estatal–local–cierre | 21: jerarquía/proporción 3:3:2; 28: bloques+pareja y 3:3:1:1; 32: reparto+algún motivo; 34: geometría+cierre descriptivos. | **Parcial.** No se ha validado la combinación completa de roles, relaciones internas y límites físicos. |
| I19 | Ejecución local con cifras variables | 02/16 ofrecen índices exploratorios; 14/20 estudian relaciones locales sin necesitar todo el esquema; 32 exige dos bloques grandes. | **Parcial.** Falta una rama local integrada que no haga obligatorios estatal, reserva, redondez ni rangos H6. |
| I20 | Diferencias regionales Sierra/Costa | 25: contrastes de motivos por región y Lima/Ica; 09/16: contexto geográfico y sesgos. | **Probado en proxies disponibles, no confirmado en general.** No convertir la ausencia militar propuesta en filtro obligatorio para todos los costeños. |
| I21 | Contraste entre planificación y ejecución de registros relacionados | 17 detecta redes, sumas y copias; 09 estudia perfiles repetidos. | **Parcial.** Una relación contable no etiqueta automáticamente un registro como plan y el otro como ejecución; falta contraste independiente de esa función. |
| I22 | Orden geográfico sur–norte, servicios fuera/dentro y «a la continua» | Hay procedencias por pieza y controles regionales, no destinos identificados por cuerda ni registros de reposición de personas. | **No identificable con los números actuales.** Necesita contexto histórico/arqueológico independiente. |
| I23 | Datación y causas de añadidos: gobierno, epidemias, estaciones | 22 audita diferencias de representaciones; no se fecha una cuerda por valer 10/20/68. | **No identificable por aritmética sola.** Se requieren fuentes o vínculos independientes. |
| I24 | Diez pasos constructivos y afirmación de «98 %» | 22 registra que faltan diez reglas enumeradas y etiquetas independientes de ejecución. | **No formalizable/validable íntegramente con este texto.** No inventar pasos ni imponer 98 % como distribución de clases. |

Los resultados positivos y negativos conservan el alcance y correcciones de sus publicaciones. Esta matriz no recalcula p ni convierte varias versiones correlacionadas en descubrimientos distintos.

El [módulo 35](./perfiles-parciales-y-datos-danados.md) añade vectores con cobertura por característica y descriptores parciales. No convierte las lagunas semánticas o inferenciales en validaciones.

## La distinción central: orden de categorías y orden de tamaños

H6 compara seis sumas con `[360,440,240,180,40,120]`, por ejemplo mediante Spearman. Eso pregunta si sus magnitudes suben y bajan de manera semejante. La propuesta del documento es otra: que ciertas categorías conservan una secuencia administrativa, incluso con cantidades de ejecución diferentes.

Una categoría puede pasar de tener el mayor subtotal a uno menor sin cambiar de lugar. Por eso **fallar H6 no demuestra desorden de categorías**, y acertarlo no demuestra haber identificado oficios. Se aclaró el rótulo en H-016 sin cambiar sus cifras ni resultados.

Para investigar la secuencia administrativa necesitamos evidencia de límites y relaciones internas que sea distinta del propio orden de tamaños. Una búsqueda de seis grupos cualesquiera no resuelve esa identificación.

## Qué indicadores conviene construir o ampliar

1. **Cadena local de relaciones y límites.** Evaluar si varios motivos aparecen en posiciones compatibles dentro del mismo bloque. Permitir cantidades variables y publicar qué posiciones están apoyadas o no son identificables. Pastores/cazadores no deben recibir etiquetas por una cifra aislada.
2. **Segmentación local desde geometría y color.** Generar candidatos mediante huecos y cambios cromáticos, además de la segmentación por grupos registrada. Después comprobar las cantidades. El documento plantea huecos menores **o** alternancia; no hay que exigir ambas cosas siempre. Cada ampliación de segmentación se debe repetir en controles.
3. **Perfil estatal más informativo.** Distinguir «tres pares distintos» de la sucesión de magnitudes de esos pares. Probar estructura ordinal y sensibilidad; no empezar imponiendo 400/150/200.
4. **Orientación y arquitectura coherentes.** Una misma dirección debe explicar las partes que se quieran vincular. Mantener una rama local sin cierre obligatorio y otra de arquitectura compuesta. Su cobertura no se debe confundir con ausencia arqueológica.
5. **Base y actualizaciones.** Definir inserciones permitidas con penalización y conservar las cuerdas añadidas en la explicación. Comparar tratamiento de subsidiarias como ajustes, detalles o sumas sin asumir cuál corresponde. La selección de la base debe pagarse en los controles.

Estas son prioridades de investigación, no indicadores ya validados. No se ha implementado todavía ese detector integrado ni se han asignado ocupaciones a piezas.

## Cómo se incorporan las seis preguntas nuevas

| Pregunta | Consecuencia para la búsqueda | Indicadores afectados |
| --- | --- | --- |
| 1. Blanco/marrón invertidos | Comparar equivalencias y contraste, sin fijar un significado universal del color. La degradación requiere tratar cobertura. | I13–I15 |
| 2. Referencia ideal frente a PEA exacta | Separar referencia y suma observada; no llamar población al total de L1 ni completar cantidades. | I01, I16, I19 |
| 3. Foto temporal, continuidad y cambio | Una estructura puede sobrevivir a variaciones; falta identificar una base con modificaciones explicables. | I16, I19, I23 |
| 4. Subsidiarias y colgantes añadidas; variantes regionales | Mantener ambos canales de cambio y una reserva opcional, sin asumir función por geografía. | I07, I16, I19–I20 |
| 5. Geometría y orden | No reemplazar segmentación física por una suma atractiva; distinguir orden de roles de orden de tamaños. | I11, I13, I17–I18 |
| 6. Mismo género con cifras variables | Buscar estructura local además de planificación; cifras cómodas y arquitectura completa son pistas opcionales, no requisitos universales. | I01, I11, I18–I21 |

Se interpreta lo añadido como contenido de la transcripción aportada por el usuario. Las afirmaciones históricas del expositor no pasan a ser etiquetas demostradas del corpus por estar escritas en la referencia.

## Vectores y clusters: una línea complementaria

Los [resultados ejecutados 36/37](./clusters-y-similares-ejecutados.md) complementan la [propuesta de vectores](./vectores-y-clusters-complementarios.md), que organiza estas características para describir piezas y tramos. Permite explorar grupos del corpus y, por separado, su compatibilidad con distintos aspectos del modelo. No sustituye la revisión de cobertura ni demuestra las ocupaciones que aún no identificamos.

Ya existe clustering en [H-009](../hallazgos/H-009-clustering-geografia-tasas-y-perfiles-repetidos/README.md), con separación débil y sesgo por ausencia de datos. Antes de repetirlo hay que corregir el diseño de variables y comprobar si el resultado agrupa estructuras o prácticas de registro.

## Evidencia y alcance de esta revisión

Fuentes principales: [H-016](../hallazgos/H-016-auditoria-bootcamp-local-estatal-y-multiplicidad/README.md), [catálogo 32/33](./catalogo-de-compatibilidad-con-el-modelo.md), [separadores 34](./separadores-y-pareja-final.md), [auditoría de controles 31](./auditoria-de-checks-y-grados-de-evidencia.md) y los scripts citados en la matriz. La propuesta no añade pruebas estadísticas ni reclasifica hallazgos existentes.

Las lagunas se establecieron comparando las definiciones operativas del código: `state_hits` del 21 no exige el orden de medias estatales; `rank_windows` del 14 compara magnitudes; el 32 exige **algún** motivo localizado y utiliza fronteras de grupos registrados; el 34 inspecciona testigos ya seleccionados. Ninguna de esas operaciones equivale por sí sola a un detector completo de roles administrativos.

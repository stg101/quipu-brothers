# Handoff — auditoría del modelo Huánuco / Bootcamp

> **Estado al detenerse:** el usuario pidió explícitamente parar el trabajo y dejar este handoff por agotamiento de tokens. **No continuar automáticamente.** Retomar cuando el usuario autorice al siguiente agente. Este archivo documenta trabajo realizado y pendientes; no declara terminada la auditoría.
>
> Repositorio: `/home/santiago/hackatons/quipu-brothers`. Fecha de trabajo: 2026-11-28. No se hicieron commits. La demo está en pausa por instrucción del usuario. Los tres subagentes fueron interrumpidos al recibir la orden de detenerse.

## 1. Qué quiere el usuario ahora

La conversación empezó construyendo una demo React, pero **la tarea vigente cambió a mejorar y verificar la investigación/data**. No seguir desarrollando la interfaz por ahora.

El usuario añadió y señaló como referencia principal:

[`recursos/oficiales/Algoritmo.Bootcamp/Algoritmo Detalle.md`](<./recursos/oficiales/Algoritmo.Bootcamp/Algoritmo Detalle.md>).

Pide:

1. Leer ese documento y orientar las hipótesis hacia lo que expone, incluyendo pasos constructivos y relaciones entre partes.
2. Revisar si los análisis previos realmente probaron esos patrones, o si probaron aproximaciones equivocadas/demasiado específicas.
3. Comprobar las hipótesis que falten, no quedarse en proponerlas.
4. Buscar **relaciones parecidas**, admitiendo escala y tolerancias justificadas, en vez de exigir los mismos números de Huánuco.
5. Revisar **cada categoría local por separado** y también los **servicios estatales**, que no se habían cubierto con la misma precisión.
6. Permite subagentes explícitamente. Se usaron los del sistema; no se necesitó Orca ni AGY.
7. Más adelante se podrá reordenar la historia de la demo por lógica explicativa, sin exigir cronología real exacta. **Eso está suspendido hasta mejorar la evidencia.**

La intención de encontrar correspondencias no autoriza inventarlas ni ajustar después umbrales para lograr significación. Ya se explicó al usuario que semejanza, regularidad estadística e identificación de ocupaciones son afirmaciones diferentes.

## 2. Reglas del repositorio que siguen vigentes

Leer `AGENTS.md` y `BASES.md` antes de retomar.

- Español para comunicación y documentación.
- Código MIT y dependencias compatibles.
- **No editar recursos oficiales originales.** El nuevo documento se ha leído y enlazado, pero no modificado.
- **No redistribuir el corpus.** Los SQLite/CSV originales siguen en `recursos/oficiales/data/`, ignorados. Los JSON privados con valores y ventanas están en `/tmp`, no en el repo público.
- Publicar únicamente evidencia derivada pequeña/documentada si procede; no copiar inventarios por cuerda al repo.
- Declarar IA por componente en README. Ya se agregó una fila para esta auditoría y subagentes.
- No crear commits con autoría de IA ni coautorías. No se hizo ningún commit.
- No tocar trabajo personal de integrantes sin avisar. No se editó `borradores/`.
- Si aparece un conflicto real con las bases, explicarlo y pedir aprobación; no usar esa regla para interrumpir análisis ordinarios ya autorizados.

## 3. Resultados más importantes que ya se encontraron

### 3.1. Error real de referencia en el script 14, corregido y reejecutado

`analisis/01_controles_nulos_h6.py` sí usaba el perfil canónico correcto:

```text
H6 = [360, 440, 240, 180, 40, 120]
rangos: 7–10 / 11–12 / 13 / 14–17 / 18 / 19–21
```

Pero el **script 14** usaba:

```text
[360, 440, 240, 120, 60, 160]
rangos: 7–10 / 11–12 / 13 / 14–16 / 17 / 18–21
```

Eso agrupaba categorías de manera distinta a `Algoritmo Detalle.md`. La comparación ordinal del vector incorrecto con el correcto da Spearman `0.942857…`: ni siquiera alcanza 0,95 contra el propio perfil correcto.

El subagente corrigió **solo la referencia y sus rangos/prosa**, con extracción/guardas desde el CSV, sin aflojar umbrales ni cambiar semilla, muestras o correcciones. Conservó el vector anterior en metadatos. También reemplazó conclusiones hardcodeadas por cifras calculadas para evitar arrastrar resultados viejos.

**Corrida principal corregida ejecutada:**

- Misma semilla `2026112806`, `B=1999`.
- Universo limpio del módulo: **331 fichas**.
- Familia de orden: **122 fichas estructuralmente elegibles** por tener ≥6 grupos completos.
- **62** tienen en el observado alguna ventana contigua completa de seis grupos no constante. No saltar NULL para fabricar ventanas.
- El conteo formal usa el universo estructural, incluyendo como cero a las fichas sin ventana observable. No presentar 331/122/62 como denominadores intercambiables.

| Perfil / umbral | Observadas | Esperadas nulo libre | Esperadas máscara fija | p cruda en ambos | Corrección ronda en ambos |
| --- | ---: | ---: | ---: | ---: | ---: |
| H6 canónico, rho ≥0,85 | 27 | 7,130065 | 8,394197 | 0,0005 | 0,036 |
| H6 canónico, rho ≥0,95 | 6 | 0,912456 | 0,998499 | 0,0005 | 0,036 |
| Monótono, rho ≥0,85 | 23 | 6,683342 | 7,896948 | 0,0005 | 0,036 |
| Monótono, rho ≥0,95 | 10 | 0,794397 | 0,919460 | 0,0005 | 0,036 |

La corrección es Holm sobre seis contrastes (`0,003`), multiplicada por 12 para la ronda (`0,036`). Los números anteriores son de la **misma muestra y mismo método** de la comparación anterior.

**Consecuencia:** el descarte anterior de «orden local puro» con `p_R6A=0,144` **no se sostiene para el vector canónico**. Ahora hay un exceso agregado compatible con ese orden numérico. Esto aún **no prueba exclusividad del perfil ni identifica oficios**.

- Ninguna ficha individual sobrevive toda la corrección de la ronda.
- `QU0521`: FWER de familia `0,043`, ronda `0,516`: no vender como hallazgo individual validado.
- Coincidencias descriptivas a rho≥0,95: `QU0109`, `QU0168`, `QU0310`, `QU0343`, `QU0465`, `QU0521`.
- A rho≥0,85: 27 canónicas y 23 monótonas, intersección 18; nueve solo canónicas, incluida `QU0184`.
- A rho≥0,95: intersección dos; cuatro solo canónicas.
- **No comparar directamente 27/23 con 52/61 de H-001:** cambian métrica, integridad y universo. H-001 usa coseno/sumas y el corpus Medium más amplio; aquí son rangos y ventanas completas en el universo filtrado.
- Las otras familias globales de la corrida corregida fueron **idénticas bit a bit** a las anteriores, según comparación del subagente.

La prueba de orden ya era flexible: Spearman conserva cualquier transformación que mantenga el orden, escala libre, ventanas y reversa. El nuevo resultado positivo viene de corregir una referencia equivocada, **no de relajar validación**.

### 3.2. `U` no significa desconocido ni roto

Se consultó directamente `okr_termination_dc` en Large y su CSV oficial:

```text
B = broken
C = cut
R = ravelled
K = knotted
D = doubled
U = unfinished — not knotted; not broken; not cut... just ends
TT = canutito
```

**Es un error interpretar U como unknown.** Tanto el agente principal como los subagentes consideramos inicialmente esa posibilidad; se retiró al leer el dominio. Queda documentado para evitar repetirla.

- Los scripts nuevos 20 y 21 conservan `U` en la muestra principal.
- Sus protocolos documentan la enmienda de dominio antes de inspeccionar agregados de la corrida final.
- El script 14 conserva U en su primaria: eso no era un fallo.
- Se ejecutó una sensibilidad del 14 excluyendo U, pero se llama **restricción por acabado**, no «integridad corregida».
- Esa sensibilidad deja N=291; orden 104 estructurales /51 observables.
- H6 rho≥0,85: 23 observadas vs7,414 esperadas máscara, p=0,0005, ronda=0,036.
- H6 rho≥0,95: cuatro vs0,904, p=0,0145, ronda=0,522: no concluyente en ese subconjunto.

No usar el directorio provisional `r6-corregida-U-estricta` como principal: el nombre fue anterior a aclarar el dominio. Preferir `r6-corregida` y `r6-corregida-sin-U-inacabadas`.

### 3.3. Las representaciones del modelo no suman lo mismo

El script nuevo **22**, ejecutado, audita fuente, categorías y sumas:

- Bloque estatal literal: `800 +300 +400 =1500`.
- Seis categorías locales canónicas: `1380`.
- Pareja de reserva: `500+500=1000`.
- Base literal de los 23 servicios: **3880**, no4000.
- Total ideal de la exposición: **4000**.
- Diferencia ideal−base literal: **120**, que **no se imputa** para cerrar.
- CSV: 26 L1; suma L1 **4028**.
- Tres L1 añadidas en órdenes22–24: `68+40+40=148`.
- `3880+148=4028`: cierra aritméticamente la representación ampliada.
- Dos subsidiarias del CSV: suman30. L1+subs=4058 es solo una suma aritmética; **no es un total censal validado**, porque no sabemos si debe sumarse cada hija como aporte adicional.
- `model_group_spacing.csv`: siete grupos; `spacing_source` es `illustrative`/`not_applicable`, **cero grupos con espaciado físico medido**.
- El CSV no registra la subsidiaria pastoral de40 en #13 que se interpreta en el documento. No fabricarla ni considerar su ausencia como refutación histórica.
- La exposición menciona diez pasos constructivos, pero este texto no enumera diez reglas computacionales completas. No decir que se validó «todo el algoritmo de diez pasos».
- La cifra «98% de ejecución» de la exposición no es una etiqueta observada ni ha quedado validada con Benford.

Además se corrigió una etiqueta equivocada del loader03: `museum` del modelo decía «Visita1562/Murra». Ahora dice «Visita1549; reconstrucción didáctica». No cambia datos numéricos.

## 4. Auditoría local nueva: script20

Archivos del subagente `local_categories`:

- `analisis/20_categorias_locales_bootcamp.py`
- `analisis/20_protocolo_categorias_locales.json`

Corrida completada reportada: **4999 permutaciones**, ~39,85s; **331 fichas,149 protocolos multibloque**; **110 contrastes con Holm conjunto dentro del módulo20**. Protocolos/hash/semilla quedan en JSON. Se reportaron40 controles sintéticos aprobados; revisar el valor final exacto si el script añadió controles posteriormente.

### Qué prueba

- Extractores: patrón `[2,1,2,1]` a escala libre y repetición de una razón libre entre dos parejas, admitiendo escala distinta entre ellas.
- Tejedores: razón10:1 a escala libre y pareja dominante/subordinada genérica≥2, sin atribución ocupacional.
- Productores: `[1,1,1,1.5]` y una relación más amplia de tres cantidades iguales/aproximadas seguidas de una mayor, o reversa.
- Artesanos: triples iguales/aproximados.
- Pastores: un singleton no es identificable. Se prueban **proxies** de padre–hija1:6/pequeña, porque la fuente interpreta ajustes, pero esa relación no existe como hija pastoral en el CSV. Nunca llamarla «pastoreo encontrado».
- Cazadores: un valor único de40, a escala libre, no distingue una ocupación; **no identificable numéricamente** con estos datos.

Tolerancias predefinidas:0,5,10,20%. En20 el error usa dispersión de razones (`max/min−1`), no exactamente la misma distancia que21. No equiparar porcentajes de tolerancia de ambos módulos sin explicar la definición.

Ventanas contiguas **dentro de un grupo OKR positivo**, sin saltar NULL/daño. Las coincidencias pueden estar dentro de grupos más largos: un triple compatible no prueba un grupo artesanal completo. Se exploran reversas/ventanas también en cada nulo.

### Dos preguntas nulas diferentes

1. **Agrupación:** barajar valores conocidos e íntegros entre las posiciones de toda la ficha, manteniendo multiconjunto por ficha, máscara, tamaños y grupos. Pregunta si relaciones se concentran en los grupos.
2. **Orden intragrupo:** barajar solo dentro de cada grupo, manteniendo también su multiconjunto. Pregunta por orden, no por la composición que ya se preserva.

Un grupo de tres valores iguales es invariante al barajado interior. **No exigir que sobreviva un nulo que conserva por construcción la propiedad**. `p=1` en ese caso no refuta la composición. El script registra invariancia y separa interpretaciones. No combinar automáticamente con `max(p)` hipótesis distintas.

### Resultados locales reportados

Hay19 contrastes del módulo con Holm≤0,05. **No son19 patrones independientes**: incluyen tolerancias, cohortes y controles correlacionados.

- Triple igual exacto:34 observadas vs12,531 esperadas en agrupación; en protocolos22 vs6,302. Holm≈0,022.
- Orden intragrupo del triple:34 vs23,850; protocolos22 vs14,027; Holm≈0,022.
- Tres iguales +uno mayor, exacto:16 vs6,948 en todas;12 vs3,985 en protocolos. Holm≈0,038/0,022.
- Esa relación al10%:32 vs17,485; protocolos21 vs10,742. Holm≈0,022/0,038.
- Vector1:1:1:1,5: solo20% dio exceso corregido,23 vs10,925; Holm≈0,022. **Mostrar también las tolerancias que no dieron exceso**, sin seleccionar solo la ganadora.
- Extractores2:1 repetido exacto:0/273 elegibles.
- Repetición de razón libre al10%:34 vs32,909; p cruda0,4442, sin exceso.
- Tejedores10:1 exacto:10 vs11,607; al10%62 vs69,577 (N320), sin exceso.
- Subsidiaria1:6 exacta:20 vs22,201; hija pequeña163 vs164,483 (N187), sin exceso.

Estos positivos son regularidades de agrupación/orden **compatibles con la forma de algunos subpatrones**. No traducen categorías laborales.

El agente informó que inició una reejecución determinista para enriquecer ejemplos privados con órdenes, valores, indicador `whole_group` y hashes de script/loader, **sin cambiar estadísticas/protocolo**. Se lo interrumpió al pedir el usuario parar. Los outputs existen, pero comprobar si esa última reejecución acabó antes de usarlos como snapshot definitivo. Puede quedar algún proceso de tool en segundo plano; interrumpir agente no garantiza matar su proceso de shell.

## 5. Auditoría estatal/espacial nueva: script21

Archivos del subagente `state_architecture`:

- `analisis/21_arquitectura_estatal_bootcamp.py`
- `analisis/21_protocolo_arquitectura_estatal.json`

Corrida final completada: ~18,83s, **1999 permutaciones**,331 limpias/149 protocolos, **44 pruebas corregidas con Holm dentro de21**. U conservada. Controles sintéticos y positivos del CSV aprobados, incluyendo primeras seis cuerdas estatales y pareja final; se verificaron NULL y transporte de grupos.

### Patrones

- Seis cuerdas contiguas con tres parejas aproximadamente iguales, en magnitudes distintas, a escala libre: análogo numérico al bloque estatal400/400,150/150,200/200. No exige esos números.
- Pareja aproximadamente igual en cualquiera de los extremos, por lectura bidireccional. **Puede ser apertura o cierre**; no identifica reserva militar.
- Balance numérico anclado en el **mayor hueco físico real**, no un corte arbitrario seleccionado para sumar mitad.
- Topología de tres hojas determinada por los **dos mayores huecos**: dos subramas principales y la rama no subdividida como reserva candidata. Se prueba balance principal con reserva libre y referencia3:3:2. No ajustar geometría según las cantidades.
- Huecos reales de Large: `START_POSITION siguiente − END_POSITION anterior`, no `SPACING` ilustrativo/ancho de clúster.
- Solo fronteras medidas entre clústeres: no conoce todos los huecos internos de clúster. Declarar cobertura y empates de mayores huecos.
- Tolerancias0/5/10/20%; aquí error relativo **simétrico** `2*abs(a-b)/(abs(a)+abs(b))`.
- Se separan valores intra-ficha, orden intragrupo y transporte de grupos compatibles por tamaño/máscara. Invariancia/baja intercambiabilidad no se vende como refutación.

### Resultados estatales reportados

- Tres pares,20%, agrupación intra-ficha: **17/284** observadas vs5,735 esperadas, p=0,0005, Holm44=0,022.
- En protocolos: **13/143** vs3,333; Holm44=0,022.
- Pareja extrema al5%: **23/235** vs12,25; protocolos **17/122** vs7,369; Holm44=0,022.
- Al10% también hay exceso de parejas extremas:32/235 y24/122.
- No sobreviven los controles de orden intragrupo con Holm. Eso no invalida la agrupación: son preguntas diferentes.
- **Geometría no concluyente:** solo15 fichas con mayor hueco único y siete con los dos huecos únicos requeridos; protocolos7/5. No hubo prueba espacial significativa.
- Cobertura insuficiente no significa que la jerarquía no exista en objetos sin mediciones completas.
- Para235 de extremos, elegibilidad se fija por máscara con al menos un extremo con dos valores intactos conocidos. El requisito≥10 se evalúa en el patrón y en cada nulo, **no se selecciona elegibilidad a partir de la magnitud observada**.

## 6. ALERTA ESTADÍSTICA PENDIENTE: multiplicidad conjunta de20+21

Los p≈0,022 citados son de las familias declaradas **por módulo**, no de toda la auditoría nueva.

-20 tiene110 pruebas.
-21 tiene44 pruebas.
-Si se hace una afirmación inferencial que abarque el bloque nuevo entero, conviene presentar también Holm sobre las **154 p crudas juntas** o justificar familias separadas por hipótesis antes de declarar significación global.
-Con1999 permutaciones, el mínimo p de21 es0,0005. En154 contrastes esa resolución puede ser insuficiente tras corrección, aunque el efecto sea fuerte. No fingir precisión debajo de1/(B+1).
-Si hace falta, aumentar B de21 conservando exactamente protocolo/tolerancias/semilla documentada, como refinamiento Monte Carlo, y recalcular. Consultar `--help` del script para flags reales. No cambiar tolerancias para rescatar un positivo.
-No mezclar automáticamente la vieja corrección de ronda14 con las154 pruebas nuevas como si fueran un único diseño confirmatorio; toda esta ampliación es exploratoria y motivada por revisar la fuente y resultados previos.
-No declarar validación semántica ni confirmación independiente fuera de muestra por sobrevivir esas correcciones.

Este es uno de los primeros pendientes del siguiente agente antes de escribir conclusiones definitivas.

## 7. Rutas de evidencia ejecutada /tmp

No borrar ni sobrescribir sin necesidad. `/tmp` puede desaparecer entre entornos; los scripts/protocolos permiten regenerar.

```text
/tmp/quipu-analisis/
  01_controles_nulos_h6.json/.md           # baselines anteriores
  14_patrones_modelo_huanuco_nulos.json/.md# antes de corrección
  ... otros reportes de las rondas

/tmp/quipu-bootcamp-audit/
  comparacion_referencia_14.csv           #36 filas derivadas, comparación reportada por subagente
  r6-corregida/
    14_patrones_modelo_huanuco_nulos.json
    14_patrones_modelo_huanuco_nulos.md
  r6-corregida-sin-U-inacabadas/
    14_patrones_modelo_huanuco_nulos.json/.md
  r6-corregida-U-estricta/                 # provisional; no interpretar U como unknown
  reference/
    22_auditoria_referencia_bootcamp.json
  local/
    20_categorias_locales_bootcamp.json    #~1,9MB; ventanas privadas, NO publicar entero
    20_categorias_locales_bootcamp.md
    20_resumen_categorias.csv              #tabla derivada agregada (~15KB)
  state/
    21_arquitectura_estatal_bootcamp.json  #~292KB; ejemplos privados
    21_arquitectura_estatal_bootcamp.md
```

**No existe al detenerse** `/tmp/quipu-bootcamp-audit/physics/` ni un script23. No asumir que se ejecutó.

## 8. Pendiente adicional detectado en H-015 (NO ejecutado)

Al revisar el significado de U se inspeccionó `run_h015_constructive_physics` en `analisis/19_m6_topcords_arboles_y_constructivo.py`.

Dos cuestiones:

1. Longitudes: `intact` excluye `B` y `U`. Como U es sin acabado/no roto, es una restricción de acabado, no una selección universal de todas las cuerdas no rotas. Cifras publicadas150/174 y−4,07cm corresponden a esa restricción.
2. **Alcance potencialmente incorrecto en la grilla de altura:** se forma `strict_tiers` a partir de todos los `okr_knot_cluster` unidos a `cord`, excluyendo artefactos, pero **no parece restringir esa rama a `clean_fichas` ni a terminaciones intactas**, aunque la documentación da a entender que sí. Hay que comprobarlo y cuantificarlo.

Se encargó al subagente `validation_audit` un follow-up para crear `analisis/23_sensibilidad_fisica_bootcamp.py` y:

- Reproducir exactamente la longitud legada150/174,−4,07cm y grilla146/153,AUC0,910.
- Comparar longitudes admitiendo U.
- Comparar grilla realmente restringida a fichas limpias y terminaciones conocidas no B, con/sin U.
- Solo esos dos mecanismos; no repetir20mil permutaciones de los árboles H-014.
- No ejecutar `main()` del19 porque escribe CSV de hallazgos: usar funciones read-only o fórmulas reproducidas con controles de equivalencia.
- Output agregado a `/tmp/quipu-bootcamp-audit/physics`, sin editar19 ni docs por su cuenta.

**El usuario ordenó parar antes de ejecutar esta tarea.** El agente fue interrumpido. En la inspección final no había script23 ni directorio physics. Este pendiente es real, no un resultado.

## 9. Archivos ya cambiados en esta auditoría

### Código/protocolos/tests nuevos o modificados

- Modificado `analisis/03_taxonomia_y_auditoria_large.py`: solo etiqueta histórica1549 en `load_huanuco`.
- Modificado `analisis/14_patrones_modelo_huanuco_nulos.py`: referencia canónica, metadata anterior, guardas, conclusiones calculadas, modo opcional de acabado y aclaraciones inferenciales.
- Nuevo `analisis/14_protocolo_correccion_bootcamp.json`.
- Nuevo `analisis/test_14_referencia_bootcamp.py`.
- Nuevo `analisis/20_categorias_locales_bootcamp.py`.
- Nuevo `analisis/20_protocolo_categorias_locales.json`.
- Nuevo `analisis/21_arquitectura_estatal_bootcamp.py`.
- Nuevo `analisis/21_protocolo_arquitectura_estatal.json`.
- Nuevo `analisis/22_auditoria_referencia_bootcamp.py`.
- Nuevo `analisis/test_22_auditoria_referencia_bootcamp.py`.

### Documentación ya actualizada

- README raíz: referencia principal enlazada, separación4000/3880/4028, fila IA de auditoría/subagentes, moderación de la afirmación Benford.
- H-001: aclaración de que falta de exceso no demuestra inexistencia de género raro; monótono más frecuente no refuta toda posibilidad Huánuco.
- H-011: reemplazado «validación histórica de ejecución» por **índice exploratorio de regularidad numérica**; los71,4% son etiquetas operativas/umbrales, no una validación del98% ni funciones históricas observadas.
- H-015: aviso de que U es unfinished, corrección de «indeterminada» y del alcance por acabado. Aún falta cuantificar el pendiente de grilla/longitud indicado arriba.

### Documentación que FALTA actualizar

- **H-010 aún conserva el descarte antiguo del orden local con p=0,144. Hay que corregirlo** con los resultados nuevos del14, sin modificar las familias que no cambiaron. Separar orden numérico positivo de semántica de las categorías, que sigue sin identificarse.
- README aún tiene afirmaciones resumidas de H-010 («se descarta orden puro») que requieren actualización coherente.
- `analisis/README.md` aún no lista20/21/22 ni la corrección de14.
- Índice `recursos/equipo/hallazgos/README.md` aún no tiene nuevo hallazgo de esta auditoría.
- Se pensaba crear **H-016** siguiendo `PLANTILLA.md`, con matriz documento→hipótesis→prueba→resultado→límite y tablas agregadas pequeñas, **pero todavía NO se creó**. Verificar que el número siga libre antes de crearlo.
- Actualizar ese hallazgo con la corrección conjunta154 si se hace, y con el alcance físico23 solo si se ejecuta.
- No reescribir guías antiguas como si siempre hubieran dicho las conclusiones nuevas. Anotar corrección/revisión y enlazar evidencia.

## 10. Pruebas ya realizadas

-22 ejecutado y sus tres tests `unittest` aprobados, incluyendo ausencia≠cero, cero explícito válido, aritmética de referencia, U del diccionario y referencia positiva canónica.
-14: el agente reportó seis controles de referencia aprobados (duplicados/ausencia, escala, reversa y NULL, entre otros). Consultar archivo para nombre exacto.
-20:40 controles sintéticos reportados, modelos escalados y reversos, tolerancias/NULL/invariancia. La corrida de4999 produjo resultados.
-21: controles sintéticos, primeras seis cuerdas y cierre del CSV, NULL y grupos; corrida final ejecutada.
-`git diff --check` pasó antes de últimas adiciones de agentes; repetir al final cuando se retome.
-No se descargaron datos externos ni se publicaron datasets.

## 11. Cómo retomar sin repetir todo

Orden recomendado, **solo después de autorización del usuario**:

1. Leer este handoff, `AGENTS.md`, `BASES.md` y el nuevo documento principal. Leer protocolos14/20/21 antes de interpretar outputs.
2. Revisar `git status` y preservar cambios existentes, especialmente la demo anterior y el documento añadido por el usuario.
3. Comprobar si acabó la última reejecución de20 y si algún proceso de herramientas quedó en segundo plano. Los agentes fueron interrumpidos.
4. Leer los JSON/reportes ya ejecutados. No relanzar todos los pipelines por rutina.
5. Revisar corrección conjunta de los154 tests nuevos y si hace falta más B para21. No cambiar criterios.
6. Ejecutar el pendiente23 de alcance físico si se decide completar la auditoría de ese punto conocido.
7. Integrar H-016/matriz de cobertura y CSV agregados pequeños; actualizar H-010, README e índice/pipeline. No publicar inventarios privados de ejemplos.
8. Resumir al usuario qué fue un error real, qué eran hipótesis distintas y qué relaciones compatibles sí aparecieron, con límites. **No volver a la demo** hasta que lo indique.

Comandos de referencia (no ejecutarlos a ciegas; comprobar opciones con `--help`):

```sh
python3 analisis/22_auditoria_referencia_bootcamp.py
python3 -m unittest discover -s analisis -p 'test_22_*.py'
python3 -m unittest discover -s analisis -p 'test_14_*.py'

# Preservar los reportes antiguos del14; elegir salida explícita.
QUIPU_OUT_DIR=/tmp/quipu-bootcamp-audit/r6-corregida python3 analisis/14_patrones_modelo_huanuco_nulos.py

# Solo sensibilidad por acabado, NO corrección automática de integridad.
QUIPU_EXCLUDE_UNFINISHED=1 QUIPU_OUT_DIR=/tmp/quipu-bootcamp-audit/r6-corregida-sin-U-inacabadas python3 analisis/14_patrones_modelo_huanuco_nulos.py

python3 analisis/20_categorias_locales_bootcamp.py --help
python3 analisis/21_arquitectura_estatal_bootcamp.py --help
```

## 12. Estado previo de la app (preservar, pero no trabajar ahora)

Hay una demo React/Vite/Motion/Lucide implementada en `app/`, aún sin commit, que funciona localmente con `npm run dev` (Vite5173 + API Python5174). Tiene ocho capítulos verticales basados en la revisión previa de H-001–H-015, lector de fuentes y explorador de52 coincidencias H-001. Su build y pruebas de navegador pasaron antes de esta auditoría.

**Su contenido quedó desactualizado por el hallazgo del vector14 y las pruebas nuevas.** No confundir sus capítulos anteriores con una integración de esta auditoría. El usuario pidió expresamente olvidarse de la demo por ahora.

Cambios previos no commiteados incluyen:

```text
app/README.md, app/package.json
app/demo/, app/index.html, app/package-lock.json
app/scripts/, app/src/, app/tsconfig.web.json, app/vite.config.mts
```

Los servidores de preview/Chrome del trabajo anterior fueron detenidos antes de pasar a investigación. No se publicó ninguna URL ni sitio. No borrar esos cambios para «limpiar» el repo.

## 13. Mensajes clave para no perder la interpretación

- Sí hubo un error real en la referencia del14, y corregirlo dio un resultado distinto sin relajar controles.
- Sí faltaba estudiar subpatrones locales y estatales por separado y con relaciones más amplias.
- No todos los análisis antiguos eran rígidos: rangos/coseno ya permitían escala/reversa; hay que nombrar qué se corrigió y qué se amplió.
- Un control que conserva una propiedad no puede refutar esa propiedad. Separar composición, orden y asociación con espacio.
- La correspondencia numérica agregada **no identifica** extractores/tejedores/artesanos en una pieza.
- Los positivos por tolerancias/cohortes correlacionadas no son descubrimientos independientes.
- Las pruebas de mayor hueco necesitan mediciones completas; siete evaluables no permiten declarar ausencia general de la jerarquía.
- No sumar automáticamente subsidiarias ni imputar120 para cerrar4000.
- U es sin acabado, no desconocido.
- Benford/redondez no validan funciones históricas ni el98% de la exposición.
- La historia final puede reorganizarse por lógica, pero debe mantener visibles errores corregidos, condiciones y resultados negativos.

**Fin del handoff. Trabajo detenido a petición explícita del usuario.**

# H-017 — Bloques semejantes y repartos sencillos a escala libre

| Campo | Valor |
| --- | --- |
| **Estado** | 🟡 Candidato; coincidencias observadas, combinación todavía no validada |
| **Pregunta guía** | Nivel 1 / 3 |
| **Autor(es)** | Equipo Quipu Brothers |
| **Fecha** | 2026-11-29 |
| **Edición del corpus** | Medium + Large, lectura conservadora de 331 fichas |
| **Quipus involucrados** | QU0168 y QU0120; QU0184 en sensibilidad al 20 %; cruces parciales QU0109/QU0552 y grupos QU0493 |
| **Uso de IA** | Codex (OpenAI): formalización, implementación de 26–33, ejecución, controles, anatomía, pruebas, diagramas y documentación; declarado por componente en el README |

**Actualización: búsqueda ampliada 32/33.** Se completó la búsqueda de todos los pares entre grupos completos, con referencias alternativas y motivos recalculados en el mismo tramo. El [catálogo actualizado](../../notas/catalogo-de-compatibilidad-con-el-modelo.md) conserva el análisis anterior y añade:

- **QU0168:** señal individual frente a mezcla de valores tras corregir 288 pruebas (Holm 0,0072; BY 0,04494), pero no corroborada tras corrección al conservar grupos completos. Sigue siendo candidato de género; el H6 global está fuera de sus ocho cuerdas de reparto.
- **QU0120:** 1 892/2 032, referencia común tentativa 4 000 y 29/31 cantidades en pasos exactos de 0,25 %. Hay un trío en el segundo bloque y H6 localizado atravesando el corte. No supera las correcciones; se conserva como candidato descriptivo.
- **QU0184:** en la exploración al 20 %, bloques 4 140/3 560 con reparto completo en pasos de 0,25 % respecto de 8 000. La diferencia de bloques es 15,06 %; no hereda las p de la búsqueda primaria al 10 %.

La calibración ampliada usa B = 39 999 uniforme, con enmienda por resolución Monte Carlo. Los conteos agregados no muestran exceso corregido. Los apartados siguientes conservan las definiciones y resultados de la etapa anterior del 30.

El [indicador complementario 34](../../notas/separadores-y-pareja-final.md) reúne huecos, jerarquía relativa, adyacencia y pareja final. No se cumple la combinación completa en los testigos principales actuales; se conserva la distinción entre datos desconocidos y condiciones observadas que no cumplen. La [revisión integral de cobertura](../../notas/cobertura-integral-del-modelo.md) identifica lo pendiente en todo el documento, incluidas las seis preguntas añadidas.

## Descripción del patrón

**La pregunta es si otras piezas comparten una manera de organizar cantidades, aunque sus números sean distintos.** Un reparto de 16 % y 35 % puede parecerse al modelo por la sencillez de sus proporciones. No necesita repetir sus tasas ni sus 4 000 unidades nominales.

Buscamos dos propiedades combinadas: dos bloques contiguos con sumas grandes semejantes y cantidades interiores que formen porcentajes sencillos respecto de una referencia común. «Sencillo» significa aquí múltiplos exactos de **1 %, 0,5 % o 0,25 %**. Por ejemplo, 3 % pertenece a las tres variantes y 2,5 % a las dos últimas. Estas variantes se solapan; no son tres pruebas independientes a favor de una pieza.

El modelo distingue una planificación nominal de 4 000, 23 servicios que suman 3 880 y una versión digital ampliada de 4 028. Sus bloques literales de servicios son **1 500 y 1 380**, más un cierre de 500/500. No se completan las 120 unidades ni se exige igualdad exacta entre bloques. Esta referencia se explica en [H-016](../H-016-auditoria-bootcamp-local-estatal-y-multiplicidad/README.md).

## Evidencia

### QU0168 reúne las propiedades en los mismos tramos

| Propiedad | Observación |
| --- | --- |
| Dos bloques adyacentes | Cuerdas 1–4: **1 000**; cuerdas 5–8: **1 000**. |
| Referencia común | **2 000**, suma observada de esos bloques; es una referencia aritmética, no una población identificada. |
| Reparto sencillo | **100 % de las cantidades positivas de cada lado** cae en pasos de 0,5 %; hay cinco cantidades distintas en la unión. |
| Localización | La igualdad y el reparto se observan dentro de las mismas ocho cuerdas. El primer lado es un grupo registrado; el segundo reúne dos grupos. |
| Otra pista previa | Perfil ordinal H6: rho = **0,956**, detectado en la pieza; no se ha comprobado su coincidencia espacial con estas ocho cuerdas. |
| Cobertura | La pieza tiene cuatro valores L1 ausentes fuera de esos tramos. No inferimos su total completo. |
| Inspección física local | Hueco real en el corte: **0,5 cm**. El otro límite entre grupos dentro de los tramos también mide 0,5 cm: el corte **no** es un separador mayor único. |

Este es un candidato más concreto que «hay números redondos»: coinciden igualdad de sumas y reparto sencillo en los mismos bloques. La inspección física evita exagerarlo: el espaciado local observado no añade una separación excepcional entre dos administraciones.

### Otros candidatos aportan partes de la evidencia

| Pieza | Coincidencias observadas | Qué falta unir |
| --- | --- | --- |
| QU0184 | Bloques semejantes; porcentajes enteros en un grupo contenido en ellos; perfil H6 y tres pares en la pieza. | El indicador actual no encuentra reparto sencillo suficiente **en ambos lados** respecto de una referencia común. |
| QU0109 | Bloques 4 196 / 4 050; H6; pareja final 105 / 107 sin reutilizarla dentro de los bloques. | El reparto interior no cumple el indicador conjunto actual. |
| QU0552 | Bloques semejantes; trío exactamente igual y pareja de extremo. | Localizar y contrastar una referencia y un reparto común a ambos lados. |
| QU0493 | Dos grupos cumplen el indicador de porcentajes enteros. | No cumple la búsqueda actual de bloques grandes semejantes. |

Estas coincidencias proceden de las notas de [millares](../../notas/auditoria-totales-millares-y-mitades.md), [bloques](../../notas/auditoria-bloques-internos-y-cierre.md) y [perfiles](../../notas/perfiles-de-parecido-al-modelo.md). No forman un nuevo Top 5 ni identifican oficios.

## Cómo reproducirlo

El [módulo 30](../../../../analisis/30_repartos_sencillos.py) lee Medium/Large mediante el cargador conservador del 21, en solo lectura. No depende de los JSON privados del 29. Requisitos en [analisis/README.md](../../../../analisis/README.md).

```sh
python3 -m unittest discover -s analisis -p 'test_30_*.py'

# Reproducir la primera definición, conservada para comparar.
python3 analisis/30_repartos_sencillos.py --definition local_5 --output /tmp/quipu-30-local --summary-dir /tmp/quipu-30-local-publico

# Revisión contextual, incluyendo la primera definición en la corrección.
python3 analisis/30_repartos_sencillos.py --prior30 /tmp/quipu-30-local-publico/30_contrastes.csv --summary-dir recursos/equipo/notas/datos/repartos-sencillos
```

La semilla es fija y B = 4 999 por control. Para la corrección conjunta más amplia se necesitan también los CSV públicos de 26/27 y 28, reproducibles mediante sus scripts. El detalle privado queda en `/tmp/quipu-repartos-sencillos/30_repartos_privados.json`.

Evidencia pública derivada, sin inventarios del corpus:

- [Candidatos y localización de los tramos](../../notas/datos/repartos-sencillos/30_candidatos.csv).
- [Contrastes de la revisión contextual](../../notas/datos/repartos-sencillos/30_contrastes.csv).
- [Primera definición, conservada](../../notas/datos/repartos-sencillos/30_contrastes_primera_definicion.csv).
- [Protocolo y enmienda explícita](../../../../analisis/30_protocolo_repartos_sencillos.json).

## Controles e incertidumbre (¿no es azar?)

### Definiciones y comprobación contra el ejemplo

En grupos completos se requieren al menos cuatro cantidades positivas, tres distintas y un mínimo de 60 % en la rejilla. La referencia D es el millar o medio millar más cercano a su suma, D ≥1 000 y distancia máxima del 5 %. Se conservan los valores originales: solo se propone una referencia.

Para combinar bloques se elige **primero el par más equilibrado**, entre fronteras de grupos completos, con al menos cuatro cuerdas y suma ≥1 000 por lado. Un grupo con valores ausentes es una barrera. Después se exige ≥60 % de cantidades positivas en la rejilla **en cada lado**, cuatro positivas por lado y tres distintas en la unión. No se escoge otro par porque dé porcentajes más favorables.

La primera definición (`local_5`) usaba diferencia ≤5 % y referencia calculada de A+B. Al comprobarla contra el modelo literal, se vio que esa conjunción era demasiado restrictiva: 1 500/1 380 difiere 8,33 %, y A+B excluye el cierre que participa en la referencia de 4 000.

La revisión (`contextual_10`) admite ≤10 %. Cuando todas las L1 son conocidas, calcula la referencia de su cuenta completa; cuando faltan valores fuera de los bloques, la calcula solo de A+B. La política depende de la disponibilidad, sin escoger la referencia que mejor encaje. Se publica `reference_scope` para distinguir ambas situaciones. Esta revisión reconoce el ejemplo literal con tasas de cuarto de punto, incluyendo el cierre en la referencia, sin añadir las 120 unidades faltantes.

**La revisión se añadió después de inspeccionar la primera corrida.** Conservamos ambas tablas y corregimos las 48 pruebas conjuntamente. Las dos definiciones son exploratorias, no una confirmación independiente. La prueba sintética verifica lo que detecta el programa; no valida su especificidad arqueológica.

### Resultado frente a los controles

Cada mezcla vuelve a elegir los bloques y la referencia antes de comprobar el reparto. Hay dos controles: valores conocidos mezclados dentro de la pieza, con ausencias fijas; y grupos completos transportados entre posiciones de igual tamaño y máscara. Se cuenta cada pieza una sola vez por condición.

| Condición contextual | Observado | Esperado mezclando valores | Esperado transportando grupos |
| --- | ---: | ---: | ---: |
| Grupos con reparto entero; referencia en millares | 3 / 203 | 1,22 | 3,00, invariante |
| Bloques + reparto en pasos de 1 %; referencia en millares | 0 / 144 | 0,007 | 0,006 |
| Bloques + reparto en pasos de 0,5 %; referencia en millares | **1 / 144** | **0,041** | **0,057** |
| Bloques + reparto en pasos de 0,25 %; referencia en millares | 1 / 144 | 0,156 | 0,391 |

El caso conjunto es QU0168. Con pasos de 0,5 %, las p crudas son 0,0406 al mezclar valores y 0,0566 al transportar grupos. **Ninguno de los 24 contrastes contextuales supera Holm-24; tampoco hay positivos tras Holm-48 o Holm-216**, que incluye los 168 anteriores de 26–28. Se conserva este límite junto a la coincidencia observada.

El indicador de grupos es matemáticamente invariante a transportar grupos completos: ese control no puede verificar la composición interna de un grupo. La comparación entre unidades del módulo 27 aporta un control diferente. En los indicadores de bloques también se publica cuántas piezas no variaron en las réplicas; la cobertura estructural no equivale a libertad suficiente de mezcla.

La aritmética puede reflejar copias, resúmenes y detalles contados a la vez, o repartos de otra naturaleza. No se atribuye un total a población ni se identifican funciones estatal/local. La búsqueda selecciona el par más equilibrado: **no agota los pares secundarios que podrían tener mejores repartos**. El catálogo literal del módulo 29 queda como exploración secundaria; su resultado negativo no descarta la característica general.

## Siguientes pasos / notas

1. **Anatomía realizada en el catálogo 33:** color, cobertura de amarres/giros, huecos, cierre y subsidiarias registrados. Ninguno de los cortes primarios es un hueco mayor único; varios campos constructivos no son evaluables.
2. **Convergencia localizada evaluada en el 32:** motivos recalculados dentro de cada tramo, con selección completa repetida en los nulos. QU0120 presenta coincidencias localizadas sin exceso agregado corregido.
3. **Cobertura ampliada en el 32:** todos los pares entre fronteras de grupos completos. La sensibilidad conserva QU0184 al 20 % y QU0161 como parecido parcial al 50 %, sin trasladar p de otras condiciones.
4. **Límite para futuras validaciones:** cortes dentro de grupos, otras referencias y confirmación independiente histórica requieren nuevas definiciones y controles. Los nulos actuales condicionan el tamaño e inventario de cada pieza; no validan por sí solos un género ni corrigen toda la selección histórica de hipótesis.

El avance actual es un candidato reproducible con coincidencias localizadas y límites identificados. Todavía no hay una firma general validada que permita reconocer estatal/local.

La [auditoría posterior de controles](../../notas/auditoria-de-checks-y-grados-de-evidencia.md) compara Holm con FDR, cuantifica la fragilidad de porcentajes exactos ante perturbaciones y conserva perfiles continuos. Las 216 pruebas recientes tampoco dan selecciones FDR al 10 %; esto mantiene el estado candidato, sin convertir la falta de significación en descarte del parecido observado.

## Exploración complementaria 36/37

Se ejecutaron [clusters, vecinos y analogías por categorías](../../notas/clusters-y-similares-ejecutados.md) con vectores parciales y cobertura explícita. Sus resultados descriptivos complementan este hallazgo; no sustituyen sus pruebas ni heredan sus p-valores. Las nuevas vecindades no son un Top 5 validado ni identificaciones de oficios.

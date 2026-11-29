# app — demo local (Quipu Brothers)

Demo React y API Python local para explorar la evidencia del equipo. La infraestructura de Postgres y las migraciones anteriores fueron retiradas; los análisis y la demo leen los archivos oficiales locales.

## Demo interactiva — seguir el hilo

Interfaz React + TypeScript + Vite, animaciones Motion e iconos Lucide. Las fuentes DM Sans e IBM Plex Mono se sirven localmente; la interfaz no depende de una CDN. React, Vite y Motion tienen licencia MIT; Lucide usa ISC; las fuentes usan SIL OFL 1.1 (sus licencias se conservan en los paquetes).

Requisitos: Node 22.12+ (o una versión más reciente compatible con Vite), npm y Python 3.11+. Descargar primero los recursos oficiales con `bash recursos/oficiales/descargar-corpus.sh`, desde la raíz. El explorador lee `data/modelo-huanuco/cords.csv` y `data/medium/quipus.sqlite`; los otros capítulos consultan las tablas derivadas y los documentos públicos del equipo en `recursos/equipo/hallazgos/`.

```sh
cd app
npm ci
npm run dev
# Abrir http://127.0.0.1:5173
```

Un único comando inicia Vite (5173) y la API Python local (5174). `Ctrl+C` detiene ambos. La demo no necesita Postgres, credenciales ni el túnel IAP. Se limita a localhost; no está publicada. Nunca exponer la API ni sus respuestas como archivos públicos: los datos del corpus mantienen las restricciones de las bases.

```sh
npm run test:demo   # Perfil H-001, fuentes acotadas y evidencia agregada Bootcamp
npm run build      # Tipado y compilación de React
npm run preview    # Vista local de la compilación, con la misma API
```

### Alojamiento de la demo completa

La preparación de Cloud Run está en [`../infra/README.md`](../infra/README.md). El contenedor sirve el frontend compilado y esta misma API Python. El corpus se monta desde un bucket privado y se copia a archivos efímeros de solo lectura; la página y `/api/*` exigen una sesión creada a partir de un enlace secreto con vencimiento. La imagen Docker no incluye los SQLite/CSV originales. Los comandos locales de esta página mantienen su comportamiento para trabajar en el equipo.

### Recorrido explicativo y presentación

El punto de entrada es `Algoritmo Detalle.md`, referencia principal del equipo. La narrativa sigue la lógica de las preguntas; **no reconstruye el orden real de ejecución**. El recorrido completo reserva «Resultados y conclusiones» para el capítulo11, después de las búsquedas, los candidatos, las cuentas y las redes. El capítulo10 reúne el balance sobre el modelo. La vista breve tiene transiciones propias y termina en su cuarto paso; no coloca ese cierre en medio del menú completo. El botón «Presentación breve» limita la navegación a cuatro capítulos; «Recorrido completo» conserva once, incluidos los ejemplos y operaciones de H-001–H-015.

- Vista breve: `http://127.0.0.1:5173/?vista=presentacion#modelo`.
- Recorrido completo: `http://127.0.0.1:5173/#modelo`.

| Capítulo | Evidencia | Función en la historia |
| --- | --- | --- |
| Leer el modelo completo | Bootcamp + H-016 | Servicios estatales, seis categorías locales y síntesis terminal; relaciones a escala libre; discrepancia 4000/3880/4028 y espaciado ilustrativo. |
| Revisar los datos | H-002, H-003, H-016 | Alertas de rotura/codificación, ancho vs. hueco y universo Bootcamp 331/149 con denominadores por prueba. |
| Explorar los parecidos | H-001 | Barrido global de 52 coincidencias, controles por orden y explicación monótona; universo distinto de Bootcamp. |
| Contrastar las relaciones | H-010, H-016 | Cada categoría local y motivos estatales por separado; tolerancias, cohortes y nulos; corrección del vector H6; color, geografía y geometría no confirmados. |
| Reunir las señales | H-003–H-004 | Top 5 histórico y sensibilidad a la dirección de nudos. |
| Seguir las cuentas | H-004–H-005 | Cabeceras de QU0184, resumen interno de QU0244 y vínculo interquipu no confirmado. |
| Ampliar la búsqueda | H-006–H-009 | Deducciones, contabilidad, gramática posicional de color y plantillas. |
| Volver a contrastar | H-010–H-011 | Pares y bordes, descarte antiguo del orden explícitamente corregido, control por tipo de nudo. |
| Conectar los registros | H-012 | Redes y pares entre colecciones, distinguiendo redescubrimientos de resultados nuevos. |
| Evaluar el conjunto | H-003, H-015, H-016 | 21/154 contrastes de cuatro familias correlacionadas; Top 5 descriptivo sin nuevo ranking; convergencia parcial y cierre explícito con cuatro relaciones numéricas, orden local corregido y límites semánticos. |
| Resultados y conclusiones | H-012, H-014, H-016; H-013/H-015 como ampliación | Historia visual en tres escalas: una cuerda resume hijas, relaciones entre quipus y cuatro formas del modelo frente al corpus. Cierre breve con alcance y límites. |

Los controles de «Contrastar las relaciones» leen `H-016/datos/resumen_multiplicidad_154.csv`, sin calcular p en el navegador ni elegir solo tolerancias positivas. Incluyen las condiciones que no pasan (por ejemplo, pareja extrema al 5 % en todas las fichas: Holm-154=0,127). La composición y el orden intragrupo son preguntas diferentes; un nulo que conserva la propiedad puede ser invariante. El error de tolerancia tampoco es idéntico en los módulos20 y21. Esquemas normalizados están rotulados como ilustraciones; no representan mediciones ni nuevos ejemplos arqueológicos.

`/api/findings/BOOTCAMP` abre exclusivamente la referencia principal y `/api/findings/H-001`…`H-016` los hallazgos. `/api/journey` carga tablas públicas agregadas, incluidos los 154 contrastes y la sensibilidad física. No hay acceso arbitrario al sistema de archivos. La app no depende de los JSON privados de `/tmp` para presentar la auditoría.

### Continuar al terminar un capítulo

El pie muestra el capítulo siguiente y permite alcanzarlo con un gesto adicional de scroll o con su botón. La navegación exige llegar al final, permanecer al menos400ms y acumular180px equivalentes de intención adicional; cada evento aporta como máximo80px. Para rueda/trackpad se pide una separación inicial de180ms respecto del gesto anterior, evitando que la inercia de llegada cambie de capítulo. En móvil se requiere comenzar un nuevo deslizamiento estando ya al final y se navega al soltar. Alejarse del final o invertir el gesto reinicia el indicador. Los diálogos y controles de entrada quedan excluidos. El último capítulo de cada recorrido no incluye esta continuación ni vuelve al inicio.

### Cabecera de lectura

La barra superior permanece visible al desplazarse y muestra el capítulo y la subsección que llega al área de lectura, incluida la sección de fuentes. El cálculo se agrupa por cuadro de animación para evitar cambios repetidos dentro del mismo apartado; las anclas dejan espacio para la barra.

La miniatura de Yupana recibe un contador de scroll mediante `stepKey`: avanza un estado del programa existente al desplazarse, como máximo cada300ms. Permanece quieta entre desplazamientos y no depende de cambiar de apartado. No tiene temporizador continuo en este modo ni representa operaciones de los hallazgos. En móvil conserva el tablero y el acceso a fuentes mediante un icono con etiqueta accesible. Sin `stepKey`, `/yupana.html` mantiene el modo continuo original. Los estilos de la miniatura están acotados a la cabecera y no importan los estilos globales de la demo aislada.

### Lectura de hallazgos

El modal de fuentes presenta los documentos con Markdown mediante `react-markdown` y `remark-gfm` (MIT): títulos, listas, citas, tablas, enlaces y bloques de código. Las tablas y los comandos largos se desplazan horizontalmente dentro del visor. El HTML incrustado no se interpreta. Los enlaces a H-001–H-016 y a la referencia principal abren el documento correspondiente en el mismo visor; otros enlaces relativos apuntan a los archivos del repositorio. Los Markdown originales permanecen intactos.

### Criterio didáctico

La diferencia entre4000/3880/4028 se presenta como una precaución de método, sin jerarquizarla como hallazgo. El paso3 del modelo explica la decisión aplicada: conservar cantidades y comparar relaciones a otras escalas, sin exigir un total4000 ni imputar diferencias. El gráfico y el desglose originales quedan disponibles en un desplegable, con su efecto sobre porcentajes y el riesgo de forzar las cuentas.

La demo se entiende sin abrir el repositorio. Los archivos y códigos de análisis quedan como respaldo en las fuentes. El hilo visible es: un ejemplo concreto despierta una pregunta; mostramos qué relación sugiere, cómo la pusimos a prueba y qué permite concluir. Las cantidades del modelo aparecen con etiquetas, su suma y el factor que explica las proporciones. Los cambios de escala parten de esas cantidades, y los ejemplos modificados se rotulan como ilustrativos.

Al inicio, un ejemplo de 40/40/40/60 frente a 40/60/40/40 explica qué cambia al reordenar las mismas cantidades; es ilustrativo y no representa una corrida estadística. La revisión de integridad distingue mediante un esquema seleccionable una cuerda intacta sin nudos, una rota y un valor no registrado, sin reconstruir objetos ni convertir ausencias en cero. Estas mejoras sustituyen explicaciones generales dentro de los pasos existentes.

Los términos técnicos se explican cuando son necesarios; fórmulas y detalles de corrección quedan en desplegables. Los resultados negativos y las correcciones conservan la misma visibilidad narrativa que los positivos.

### Exploraciones complementarias

Las explicaciones existentes se conservan. Los desplegables añaden comparaciones concretas sin crear capítulos adicionales:

- Modelo, paso2: parejas de Huánuco junto a cinco parejas documentadas de QU0184, y un esquema que distingue mezclar dentro de grupos de mezclar entre grupos. Las cantidades del segundo esquema son ilustrativas y sus datos ausentes permanecen en su sitio.
- Patrones, paso2: pareja ilustrativa100/108 para explicar la diferencia relativa simétrica. Su tolerancia se sincroniza con el gráfico del corpus; el ejemplo no se usa como evidencia arqueológica.
- Candidatos, paso2, y Alcance, paso2: presencias agregadas entre18 configuraciones por pieza. Las marcas están agrupadas por resultado, sin atribuirlas a configuraciones individuales.
- Capítulo final, paso1: seleccionar una hija resalta su aporte dentro de la suma. Paso2: desplegable con una igualdad y una aproximación para cada destino de Incahuasi.

`/api/network-examples` devuelve exclusivamente cuatro conexiones seleccionadas: grupos6 y9 de QU0502 frente a cuerdas28/45 de QU0487 y7/21 de QU0499. Se cotejaron con el recorrido de `score_m2_pair` del módulo17, reproduciendo los conteos18/33 y15/33 y sus puntuaciones. La API lee las nueve cantidades de cada grupo directamente de Medium en modo de solo lectura y valida completitud y tolerancia. No exporta archivos ni agrega esas cuerdas a los assets compilados. El servidor privado aplica a esta ruta la misma sesión obligatoria que al resto de `/api/*`. Los resultados científicos y el texto de conclusiones no cambian. La idea de juego queda fuera de esta implementación.

### Fragmentos animados

Dos prototipos SVG complementan los ejemplos existentes y se abren a demanda:

- Modelo, paso2, dentro de «Explorar qué cambia y qué se conserva en un control»: «Ver cómo se mueven las cantidades sobre las cuerdas» recorre original → mezcla intragrupo → mezcla entre grupos. Las identidades persisten, se conservan los siete valores y el hueco ausente queda fijo. El dibujo se apila en pantallas estrechas y actualiza las mismas cifras explicativas de arriba.
- Capítulo final, paso1: «Recorrer la suma sobre un fragmento de cuerdas» ilumina cada hija y acumula su aporte hasta comparar el detalle con el padre. Usa los tres ejemplos documentados de QU0333 y comparte la selección de hija con la cuenta existente. Cambiar de ejemplo reinicia el prototipo.

`CordStroke` comparte el tratamiento visual de las cuerdas entre el renderizador original y estos fragmentos. No se generan marcas de nudo ni se atribuyen medidas o posiciones al objeto. Las animaciones solo empiezan con un botón, ofrecen pausa/avance/reinicio y se detienen al cerrar el desplegable o abandonar el capítulo. Con `prefers-reduced-motion` se ofrece avance manual sin movimiento. No se añaden dependencias, cálculos científicos ni datos del corpus.

### Un cierre que muestra la evidencia

El capítulo final se rediseñó como una historia en tres escalas, sustituyendo el perfil abstracto de «posiciones» y el resumen extenso añadido después. Primero muestra una cuenta real de QU0333: valor de la cuerda padre, hijas y suma, con tres ejemplos seleccionables. Después compara QU0502 con QU0487/QU0499 en Incahuasi; una cuadrícula distingue igualdades exactas, aproximaciones y casos sin coincidencia. Por último contrasta cuatro formas del modelo con conteos originales y controles del corpus. La conclusión breve separa operación comprobable, compatibilidad con el modelo y significado histórico abierto.

La vista breve conserva ese mismo cierre compacto. Las cifras de método, la evidencia física y la diferencia entre seis cuerdas de un grupo y seis categorías históricas quedan como ampliaciones desplegables o fuentes, sin abrir la historia ni duplicar los capítulos previos. No se modifican análisis ni resultados.

### Gráficos para explicar la comparación

Los gráficos conservan las fuentes, el verde y el terracota de la demo, sin bibliotecas nuevas. En «Contrastar las relaciones», las cuatro tolerancias se ven juntas, con barras desde cero y una escala compartida para originales y promedio de mezclas. Cada columna selecciona la comparación que se desarrolla abajo. Las cohortes y el tipo de control mantienen ambos gráficos sincronizados.

Debajo de los conteos, una franja muestra el intervalo central de las mezclas (percentiles2,5/97,5), un círculo su promedio y un rombo el conteo original. No es un intervalo de confianza del efecto. El original fuera de esa zona no sustituye la decisión por Holm-154; la corrección sigue visible y separada. Los intervalos provienen de las corridas auditadas, no de una campana ni de réplicas inventadas para el dibujo.

En «Delimitar el avance», cada cuadrado representa un contraste positivo, agrupado por cuatro familias: triples11, trío+mayor4, tres parejas2 y pareja extrema4. Explica por qué los21 resultados comparten hipótesis y datos, y no constituyen21 descubrimientos independientes.

Los154 intervalos públicos se leen de `H-016/datos/intervalos_controles_154.csv`. Para regenerarlos, ejecutar primero los módulos20 y21 con B4999 según H-016, y después:

```sh
cd app
npm run charts:summary
```

El extractor comprueba que cada conteo y promedio coincida con la tabla Holm-154 publicada. Solo exporta las claves del contraste, dos límites y B; nunca las ventanas ni los inventarios privados. La demo usa el CSV versionado y no necesita los JSON privados de `/tmp` para funcionar.

### Guion sugerido para una exposición de cinco minutos

El recorrido breve facilita la demo en vivo; este guion no reemplaza unas láminas independientes. Las bases contienen tiempos distintos entre la tabla de entregables y el cronograma: confirmar el slot con la organización y ajustar el ensayo.

| Tiempo orientativo | Pantalla | Idea a explicar |
| --- | --- | --- |
| 0:00–0:45 | Modelo, secciones1–2 | «Partimos de relaciones del modelo: parejas estatales, categorías locales y síntesis. Buscamos formas semejantes a cualquier escala, no copias de los números». |
| 0:45–1:20 | Auditoría, sección4 | «Primero distinguimos daño y lectura de planificación. Conservamos 331 fichas; 149 son protocolos multibloque. Cada prueba declara sus evaluables». |
| 1:20–2:40 | Patrones, secciones1–2 | Mostrar triple exacto y tres pares al20%; cambiar una tolerancia para mostrar una condición negativa. «21 contrastes sobreviven Holm-154; son cuatro familias correlacionadas, sin identificar oficios». |
| 2:40–3:25 | Patrones, sección3 | «Un error de referencia nuestro ocultaba el orden local. Lo corregimos y repetimos sin aflojar umbrales: p de ronda0,036. Ninguna pieza individual queda validada». |
| 3:25–4:10 | Patrones, sección4 | «No confirmamos color dual ni diferencias regionales; la geometría tiene baja cobertura. Esos límites quedan visibles». |
| 4:10–5:00 | Alcance, secciones2–3 | Mostrar QU0184 y QU0242: «El Top5 prioriza inspección, no traducción. H6 no coocurre con los demás motivos; cuatro coincidencias no pasan Holm-12. Dejamos relaciones reproducibles para la siguiente prueba arqueológica». |

La convergencia del script25 conserva el ajuste por bloque y añade Holm conjunto de12 entre cohortes/variantes: ≥4 en el primario pasa de0,041 por bloque a0,164 conjunto. El nulo independiente rompe el solapamiento lógico triple/trío+mayor y no demuestra la arquitectura conjunta del modelo. No se mezcla esta corrección con Holm-154 ni con la ronda histórica del14.

**Evidencia y límites:** el servidor agrupa las cuerdas 7–21 del CSV de Huánuco en los seis tramos cromáticos del perfil H6: `[360, 440, 240, 180, 40, 120]`. No son los siete grupos de espaciado de `model_group_spacing.csv` (los espaciados del modelo son ilustrativos). Busca en Medium las mejores ventanas de seis grupos OKR consecutivos con sumas positivas, al menos 80 % de valores conocidos y coseno ≥ 0,95; permite ambos sentidos y conserva `NULL ≠ 0`. Replica las 52 fichas de [H-001](../recursos/equipo/hallazgos/H-001-jerarquia-magnitudes-y-controles-nulos/README.md), incluidas sus limitaciones. El servidor no ejecuta el análisis científico de permutaciones durante la interacción: los resultados 52 / 22,093 y 52 / 61 están documentados en H-001. La mezcla de pantalla solo ilustra el movimiento de grupos completos. Las cuerdas se dibujan en su orden (o sentido inverso indicado); las longitudes y geometrías de los nudos no se reconstruyen. Los colores son aproximaciones de códigos, no mediciones del objeto.

Los registros oficiales se leen en memoria y **no** se copian al bundle de React ni se versionan. La API devuelve solo los tramos coincidentes para exploración local. El uso de IA está declarado por componente en el README raíz.

```
app/
├── package.json         # React, Vite, TypeScript y comandos de la demo
├── demo/                # API Python local, pruebas y extracción de intervalos agregados
├── scripts/dev.mjs      # inicia y detiene API + Vite
└── src/                 # recorrido React, capítulos y dibujos interactivos
```

## Datos: nunca se commitean

El corpus se lee de `recursos/oficiales/data/`, ignorado por Git. El repositorio conserva código y resultados agregados documentados, sin las bases oficiales ni credenciales.

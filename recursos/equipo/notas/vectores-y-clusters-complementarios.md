# Vectores de características: explorar grupos y comparar con el modelo

Diseño y ejecución, 29 de noviembre de 2026. Codex (OpenAI): revisión, especificación, implementación y pruebas. **La nueva exploración ya se ejecutó en los módulos 36/37:** [resultados, gráficos, vecinos y analogías por categorías](./clusters-y-similares-ejecutados.md). Esta nota conserva el razonamiento del diseño; el informe distingue lo implementado de las extensiones pendientes.

Ya se materializó una [matriz de 576 fichas ×18 descriptores](./datos/vectores-parciales/35_vectores_parciales.csv), con [disponibilidad separada](./datos/vectores-parciales/35_disponibilidad.csv). La nota de [perfiles parciales](./perfiles-parciales-y-datos-danados.md) explica cómo aprovechar partes intactas. Es la entrada del nuevo análisis, conservando cobertura por característica. No incorpora como observadas las características aún pendientes.

## Dos preguntas que se complementan

1. **Compatibilidad con el modelo:** qué piezas o tramos comparten sus propiedades y con qué evidencia. Puede haber varias versiones de referencia: planificación, ejecución local y arquitectura compuesta.
2. **Agrupación del corpus:** qué combinaciones observadas de propiedades reúnen piezas parecidas entre sí, aunque no se parezcan a Huánuco.

El modelo debe proyectarse **después** de formar los grupos, sin usar su cercanía para elegir el número de clusters o retocar los pesos. Una pieza puede ser cercana al modelo sin pertenecer a un cluster muy separado, y un cluster puede ser interesante sin contenerlo.

## Qué representa un vector

Una fila puede representar una pieza o un tramo identificado. Hay que conservar esa unidad: no mezclar la mejor geometría de un sitio de la pieza con el mejor reparto de otro sitio y llamarlo una sola arquitectura.

Ejemplo conceptual:

`v = [relaciones_numéricas, organización_de_grupos, reparto, color, geometría, jerarquía_de_cuerdas]`

Cada familia contiene varias medidas observables:

| Familia | Variables posibles | Precaución |
| --- | --- | --- |
| Relaciones numéricas | Repeticiones, pares/tríos, razones aproximadas, balance de bloques, perfiles repetidos. | Incluir grados continuos; distinguir máximo por pieza de coincidencia localizada. |
| Organización de grupos | Tamaños relativos, regularidad, número de posiciones, relaciones consecutivas y orientación. | No llamar ocupaciones a grupos sin identificarlas; el tamaño de la pieza puede explicar oportunidades de match. |
| Reparto | Fracción cerca de una rejilla, distancia a ella y ajuste de referencia. | Porcentajes y múltiplos pueden duplicar información. No hacer obligatoria la redondez para ejecución. |
| Color | Contraste, alternancia, diversidad, bicolor/moteado y alineación con límites. | Usar relaciones entre colores, no su significado universal; registrar cobertura. |
| Geometría | Prominencia de huecos, jerarquía relativa y alineación de cortes/cierre. | Medidas desconocidas no son cero; las longitudes requieren escala comparable. |
| Jerarquía y construcción | Subsidiarias registradas, relaciones padre–hijas, R/V y S/Z cuando se conocen. | Una variable ausente no equivale a una construcción inexistente. No sumar hijas al total sin justificación. |

Los rasgos pendientes de la [matriz integral](./cobertura-integral-del-modelo.md), como una secuencia de roles locales identificados, **no se rellenan con ceros ni con H6 como sustituto**. Se incorporarán cuando exista una medida defendible.

## Lo que ya se intentó y qué aprendimos

[H-009](../hallazgos/H-009-clustering-geografia-tasas-y-perfiles-repetidos/README.md) ya construyó vectores para 331 fichas con 19 rasgos y dos indicadores de ausencia. Comparó Ward/average y K de 4 a 9; el modelo se proyectó después.

La mejor partición completa fue Ward K=6, con silhouette≈0,089, estabilidad ARI≈0,390 y p=0,330 en su control de selección. Un grupo de 82 fichas, 53 de serie AS, recogía en parte ausencia de metadatos R/V y S/Z. Es una partición descriptiva débil, no una demostración de seis géneros.

Además, sus variables incluyen componentes redundantes de tamaño y algunos rasgos numéricos calculados desde valores conocidos sin aplicar a cada cuerda la máscara conservadora actual. Una revisión debe reconstruirlos desde la lectura vigente, no copiar esa matriz como si todas sus definiciones fueran equivalentes a las del 21/32.

El nulo de columnas independientes de H-009 rompe también dependencias algebraicas y patrones de ausencia. Su resultado y límites se conservan; no se transforma ese nulo en una prueba universal de que nunca existan grupos.

## Diseño para una nueva exploración

1. **Diccionario de variables.** Definición, escala, unidad, fuente, familia, datos necesarios y significado de ausente. Calidad y cantidad de observaciones acompañan al vector; no se usan automáticamente como rasgos de género.
2. **Vistas comparables.** Una vista general del corpus y otra de tramos comparables con indicadores del modelo. Evitar que 187 piezas sin oportunidad estructural de un test parezcan 187 negativos.
3. **Escalas y pesos.** Normalizar y equilibrar familias, para que diez variantes del mismo reparto no pesen diez veces más que geometría. Dejar sensibilidad sin datos constructivos y sin variables absolutas de tamaño.
4. **Datos faltantes.** Conservar máscaras. Comparar una cohorte de cobertura suficiente con una distancia que omita solo dimensiones desconocidas y publique cuánta información comparte cada par. No agrupar pares casi sin dimensiones comunes ni imputar cero.
5. **Clustering exploratorio.** Comparar un rango declarado de soluciones, incluyendo la posibilidad de no tener grupos bien separados. Una distancia con ausencias no debe pasarse automáticamente a Ward como si fuera euclídea ([condición documentada por SciPy](https://docs.scipy.org/doc/scipy/reference/generated/scipy.cluster.hierarchy.linkage.html)). PCA/UMAP sirven para inspeccionar, no para demostrar separación por una imagen.
6. **Estabilidad y sesgos.** Repetir con submuestras por pieza/colección, familias de rasgos y pesos; describir tamaño, cobertura, museo/catálogo y procedencia después de agrupar. Si un grupo se explica por documentación, se etiqueta así.
7. **Interpretación.** Describir qué rasgos distinguen cada grupo, mostrar ejemplos y contraejemplos y proyectar las referencias del modelo al final. No elegir K=6 porque el modelo mencione seis categorías internas: categorías dentro de una pieza y clusters entre piezas son unidades distintas.

## Resultado esperado de esa línea

Una matriz auditable de rasgos y cobertura; grupos o vecindades descriptivas con estabilidad; explicación de lo que reúne y separa las piezas; y una comparación posterior con las distintas facetas del modelo. Si no aparecen grupos sólidos, una búsqueda de vecinos parecidos y perfiles continuos sigue siendo útil.

El [informe ejecutado](./clusters-y-similares-ejecutados.md) complementa H-009 y la búsqueda de correspondencias. Incluye 292 piezas en clustering, 571 representantes disponibles para vecinos y búsqueda de analogías en 576 fichas. La comparación con/sin construcción y los grupos pequeños se conservan explícitamente. La secuencia completa de categorías locales identificadas sigue pendiente.

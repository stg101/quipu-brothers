/** Orden explicativo: modelo → auditoría → patrones → alcance → evidencia complementaria.
 * No representa la cronología real de los experimentos.
 */
const complementaryChapters = [
  { id: 'huanuco', title: 'Explorar los parecidos', period: 'El parecido global', sources: ['H-001'],
    heading: 'Un parecido global también necesita controles.', intro: 'Encontramos 52 tramos de quipus con una distribución de cantidades parecida a Huánuco. Podemos mirar sus cuerdas una a una. Pero antes de interpretar ese parecido, había que preguntar si el orden importaba y si otra distribución más sencilla encontraba lo mismo.',
    sections: ['El punto de partida', 'Los parecidos', 'La prueba del orden', 'Otra explicación', 'Lo que cambió'],
    bridge: 'Un parecido abre una pista. ¿Qué piezas merecerían más atención si además coincidieran otras características?' },
  { id: 'auditoria', title: 'Revisar los datos', period: 'Integridad y cobertura', sources: ['H-002'],
    heading: '¿Y si la pista era una rotura?', intro: 'Algunos quipus parecían estar llenos de cantidades redondas. Fuimos a las fichas más detalladas y encontramos cuerdas rotas, lecturas dudosas y distancias mal interpretadas. La búsqueda tenía que empezar por una auditoría.',
    sections: ['Comparar lo comparable', 'La pista engañosa', 'Distancias reales', 'Qué registros pudimos usar'],
    bridge: 'Con los datos y sus límites definidos, podemos contrastar cada relación del modelo por separado.' },
  { id: 'candidatos', title: 'Reunir las señales', period: 'Cinco piezas para estudiar', sources: ['H-003', 'H-004'],
    heading: 'Una señal llama la atención. Varias merecen una visita.', intro: 'Una pieza podía tener cantidades parecidas y una estructura distinta. Para decidir cuáles mirar más de cerca, reunimos pistas de sus cantidades, separaciones, cuerdas hijas y dirección de los nudos. Así llegamos a cinco candidatos, cada uno con razones y dudas propias.',
    sections: ['La selección', 'Una decisión cambia la evidencia', 'Mirar la construcción'],
    bridge: 'Los candidatos nos llevaron a mirar dentro de cada quipu: ¿había cantidades que resumían otras?' },
  { id: 'cuentas', title: 'Seguir las cuentas', period: 'Cuentas internas', sources: ['H-004', 'H-005'],
    heading: 'Del parecido a una cuenta comprobable.', intro: 'La inspección interna de QU0184 reveló una cabecera cercana a la suma de sus cuerdas hijas. Después seguimos un vínculo físico hacia tres quipus de Leymebamba. Compartir un atado, sin embargo, no demostraba que sus cuentas se sumaran entre sí.',
    sections: ['Una cabecera y sus detalles', 'Tres quipus atados', 'Hasta dónde llega la relación'],
    bridge: 'Había mecanismos distintos. Ampliamos la búsqueda a operaciones, colores y estructuras repetidas en todo el corpus.' },
  { id: 'corpus', title: 'Ampliar la búsqueda', period: 'Reglas complementarias', sources: ['H-006', 'H-007', 'H-008', 'H-009'],
    heading: '¿Qué reglas aparecían sin imponer el molde?', intro: 'Buscamos restas repetidas, cuentas que cerraran, funciones del color y perfiles que reaparecieran entre grupos. También comprobamos si agrupar automáticamente los quipus producía familias fiables.',
    sections: ['La misma resta', 'Una cuenta casi exacta', 'Color y posición', 'Plantillas, no familias inventadas'],
    bridge: 'Las regularidades complementarias también necesitan descartes honestos y controles sobre explicaciones alternativas.' },
  { id: 'contrastes', title: 'Volver a contrastar', period: 'Controles y descartes', sources: ['H-010', 'H-011'],
    heading: 'Volvimos al modelo. También a nuestras dudas.', intro: 'Revisamos pares iguales, razones fijas, cuerdas sin nudos y el supuesto papel del color azul. Después distinguimos patrones que se repetían en distintos conjuntos de los que dependían del sitio, del registro o del tipo de nudo.',
    sections: ['Qué resistió', 'Qué no pudimos generalizar', 'El control cambia la lectura'],
    bridge: 'Algunas relaciones parecían extenderse más allá de una sola pieza. La siguiente prueba fue buscar redes de cuentas.' },
  { id: 'redes', title: 'Conectar los registros', period: 'Relaciones entre piezas', sources: ['H-012', 'H-006', 'H-009'],
    heading: 'Un quipu puede continuar en otro.', intro: 'Construimos un detector de consolidación entre piezas y lo contrastamos con pares y tríos de otros sitios. Redescubrió la red conocida de Puruchuco y señaló una segunda cadena de cuentas en Incahuasi.',
    sections: ['De los detalles al resumen', 'Copias entre colecciones', 'Qué hacían las plantillas'],
    bridge: 'La evidencia material y los controles de sensibilidad completan la revisión de estas relaciones.' },
  { id: 'revalidacion', title: 'Revalidar lo encontrado', period: 'Sensibilidad y cierre', sources: ['H-008', 'H-010', 'H-012', 'H-013', 'H-014', 'H-015', 'H-016'],
    heading: 'Una última vuelta a la evidencia.', intro: 'Las revisiones finales precisaron qué cuerdas eran vecinas, qué árboles seguían siendo excepcionales tras buscar en muchas piezas y qué mediciones físicas aportaban evidencia independiente. Algunas afirmaciones se sostuvieron; otras se limitaron.',
    sections: ['Seis posiciones, otro perfil', 'Una cuerda y sus hijas', 'La evidencia material', 'Conclusiones y hallazgos principales'],
    bridge: 'El recorrido termina en relaciones verificables y límites explícitos. El significado de las categorías sigue siendo una pregunta abierta.' },
] as const;
const modelChapter = { id: 'modelo', title: 'Leer el modelo completo', period: 'La pregunta histórica', sources: ['BOOTCAMP', 'H-016'],
  heading: '¿Qué relaciones de Huánuco reaparecen en otros quipus?',
  intro: 'En Huánuco conservamos una pista excepcional: una lectura histórica relaciona las cuentas de un quipu con servicios prestados al Inca. Allí aparecen parejas de cantidades iguales, oficios agrupados y una organización entre servicios estatales y locales. ¿Podrían esas relaciones ayudarnos a reconocer algo en otros quipus?',
  sections: ['Una lectura que da pistas', 'Cambiar cantidades, conservar relaciones', 'Aclarar qué comparamos'],
  bridge: 'Antes de comparar las relaciones, necesitamos distinguir cuerdas legibles, roturas y mediciones ausentes.' } as const;
const patternChapter = { id: 'patrones', title: 'Contrastar las relaciones', period: 'Poner el parecido a prueba', sources: ['BOOTCAMP', 'H-010', 'H-016'],
  heading: '¿Las relaciones de Huánuco reaparecían en otras piezas?',
  intro: 'Ya sabíamos qué buscar y qué registros podíamos comparar. La siguiente pregunta era más exigente: ¿esas formas aparecían más de lo que encontraríamos al mezclar las mismas cantidades? Algunas sí; otras no. Y una revisión de nuestro propio punto de partida cambió una conclusión.',
  sections: ['Las repeticiones locales', 'La pista de las parejas', 'Un error que cambió la búsqueda', 'Las pistas que faltaban'],
  bridge: 'Habíamos encontrado relaciones que resistían sus controles. ¿Aparecían juntas en las mismas piezas y qué nos permitían decir sobre ellas?' } as const;
const scopeChapter = { id: 'alcance', title: 'Resultados y conclusiones', period: 'Qué encontramos y qué falta', sources: ['H-003', 'H-015', 'H-016'],
  heading: 'Relaciones verificables. Una traducción todavía abierta.',
  intro: 'Las pruebas nos permitieron distinguir algunos parecidos de las coincidencias fáciles. Al volver a las piezas, surgió la pregunta decisiva: ¿reunían varias de esas relaciones y podíamos explicar qué significaban? Aquí se ve lo que logramos comprobar y dónde sigue abierta la investigación.',
  sections: ['Qué aprendimos', 'Volver a las cinco piezas', '¿Las pistas aparecían juntas?', 'Conclusiones sobre el modelo'],
  bridge: 'El recorrido principal termina aquí. Los capítulos siguientes permiten inspeccionar los parecidos globales, las piezas y las operaciones que completan la evidencia.' } as const;
export const chapters = [modelChapter, complementaryChapters[1], patternChapter, scopeChapter,
  complementaryChapters[0], ...complementaryChapters.slice(2)] as const;
export const presentationRoute = ['modelo', 'auditoria', 'patrones', 'alcance'] as const;
export type Chapter = (typeof chapters)[number];
export type JourneyData = { taxonomy: Record<string, string>[]; artifacts: Record<string, string>[]; candidates: Record<string, string>[]; physics: Record<string, string>[]; bootcamp: Record<string, string>[]; physics_audit: Record<string, string>[] };

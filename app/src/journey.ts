/** Orden explicativo: modelo → auditoría → búsquedas → piezas y cuentas → balance → cierre.
 * No representa la cronología real de los experimentos.
 */
const complementaryChapters = [
  { id: 'huanuco', title: 'Explorar los parecidos', period: 'El parecido global', sources: ['H-001'],
    heading: 'Un parecido global también necesita controles.', intro: 'Encontramos 52 tramos de quipus con una distribución de cantidades parecida a Huánuco. Podemos comparar las sumas y proporciones de esos grupos. Pero antes de interpretar ese parecido, había que preguntar si el orden importaba y si otra distribución más sencilla encontraba lo mismo.',
    sections: ['El punto de partida', 'Los parecidos', 'La prueba del orden', 'Otra explicación', 'Lo que cambió'],
    bridge: 'El parecido global aportaba una pista, pero no era exclusivo de Huánuco. ¿Qué pasaba al comprobar por separado las relaciones de cada parte del modelo?' },
  { id: 'auditoria', title: 'Revisar los datos', period: 'Integridad y cobertura', sources: ['H-002', 'PARCIALES'],
    heading: '¿Y si la pista era una rotura?', intro: 'Algunos quipus parecían estar llenos de cantidades redondas. Fuimos a las fichas más detalladas y encontramos cuerdas rotas, lecturas dudosas y distancias mal interpretadas. La búsqueda tenía que empezar por una auditoría. Después ampliamos la comparación a las partes legibles de piezas incompletas.',
    sections: ['Comparar lo comparable', 'La pista engañosa', 'Distancias reales', 'Qué registros pudimos usar'],
    bridge: 'Con los datos y sus límites definidos, empezamos por una búsqueda global: ¿qué tramos repartían sus cantidades de una manera parecida al modelo?' },
  { id: 'candidatos', title: 'Reunir las señales', period: 'Cinco piezas para estudiar', sources: ['H-003', 'H-004', 'SIMILARES'],
    heading: 'Una señal llama la atención. Varias merecen una visita.', intro: 'Una pieza podía tener cantidades parecidas y una estructura distinta. Para decidir cuáles mirar más de cerca, reunimos pistas de sus cantidades, separaciones, cuerdas hijas y dirección de los nudos. Así llegamos a cinco candidatos, cada uno con razones y dudas propias. Los vecinos y repartos nuevos complementan esa selección; no constituyen un reemplazo validado.',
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
    bridge: 'Ya vimos relaciones dentro de una pieza y entre piezas. Antes de cerrar, toca reunir la evidencia: ¿las pistas del modelo también aparecen juntas y hasta dónde permiten interpretar?' },
  { id: 'revalidacion', title: 'Resultados y conclusiones', period: 'De una cuerda al conjunto', sources: ['H-008', 'H-010', 'H-012', 'H-013', 'H-014', 'H-015', 'H-016', 'REPARTOS', 'SIMILARES'],
    heading: 'De un número a una forma de llevar cuentas.', intro: 'Reunimos los parecidos localizados y el mapa de candidatos con tres escalas de evidencia: una cuerda que reúne a sus hijas, cuentas que se relacionan entre piezas y formas de Huánuco que reaparecen en el conjunto. Cada paso permite una conclusión distinta.',
    sections: ['Una cuerda reúne el detalle', 'La cuenta continúa en otra pieza', 'El modelo frente al conjunto', 'Nuestra conclusión'],
    bridge: 'El aporte es comprobar operaciones y priorizar piezas con evidencia. Relacionarlas con una misma función histórica requiere una nueva comprobación arqueológica.' },
] as const;
const modelChapter = { id: 'modelo', title: 'Leer el modelo completo', period: 'La pregunta histórica', sources: ['BOOTCAMP', 'H-016'],
  heading: '¿Qué relaciones de Huánuco reaparecen en otros quipus?',
  intro: 'En Huánuco conservamos una pista excepcional: una lectura histórica relaciona las cuentas de un quipu con servicios prestados al Inca. Allí aparecen parejas de cantidades iguales, oficios agrupados y una organización entre servicios estatales y locales. ¿Podrían esas relaciones ayudarnos a reconocer algo en otros quipus?',
  sections: ['Una lectura que da pistas', 'Cambiar cantidades, conservar relaciones', 'Qué tomamos del modelo'],
  bridge: 'Antes de comparar las relaciones, necesitamos distinguir cuerdas legibles, roturas y mediciones ausentes.' } as const;
const patternChapter = { id: 'patrones', title: 'Contrastar las relaciones', period: 'Poner el parecido a prueba', sources: ['BOOTCAMP', 'H-010', 'H-016'],
  heading: '¿Las relaciones de Huánuco reaparecían en otras piezas?',
  intro: 'Ya sabíamos qué buscar y qué registros podíamos comparar. La siguiente pregunta era más exigente: ¿esas formas aparecían más de lo que encontraríamos al mezclar las mismas cantidades? Algunas sí; otras no. Y una revisión de nuestro propio punto de partida cambió una conclusión.',
  sections: ['Las repeticiones locales', 'La pista de las parejas', 'Un error que cambió la búsqueda', 'Las pistas que faltaban'],
  bridge: 'Algunas relaciones merecían atención, pero ninguna traducía por sí sola un quipu. ¿Qué más podíamos encontrar si admitíamos aproximaciones y buscábamos repartos sencillos en tramos concretos?' } as const;
const scopeChapter = { id: 'alcance', title: 'Evaluar el conjunto', period: 'Qué sostienen las pistas juntas', sources: ['H-003', 'H-015', 'H-016', 'REPARTOS', 'SIMILARES'],
  heading: 'Relaciones verificables. Una traducción todavía abierta.',
  intro: 'Las pruebas nos permitieron distinguir algunos parecidos de las coincidencias fáciles. Al volver a las piezas, surgió la pregunta decisiva: ¿reunían varias de esas relaciones y podíamos explicar qué significaban? Aquí se ve lo que logramos comprobar y dónde sigue abierta la investigación.',
  sections: ['Qué aprendimos', 'Volver a las cinco piezas', '¿Las pistas aparecían juntas?', 'Balance sobre el modelo'],
  bridge: 'Distinguimos relaciones comprobables, parecidos parciales y significados todavía abiertos. Cerremos el recorrido viendo qué podemos demostrar en una cuerda, entre piezas y frente al modelo.' } as const;
const repartitionChapter = { id: 'repartos', title: 'Buscar repartos semejantes', period: 'Categorías, bloques y porcentajes', sources: ['SIMILARES', 'PARCIALES', 'REPARTOS', 'SEPARADORES', 'COBERTURA'],
  heading: 'Compartir una forma de repartir, aunque cambien los números.',
  intro: 'No buscábamos copias de Huánuco. Ampliamos las coincidencias por categoría, aprovechamos fragmentos legibles y buscamos dos bloques con sumas parecidas y divisiones sencillas. Aparecieron casos concretos; los controles mostraron hasta dónde podíamos interpretarlos.',
  sections: ['Semejanzas por categoría', 'Dos bloques, un reparto', 'La oportunidad de encontrar por azar'],
  bridge: 'Ya teníamos parecidos localizados. ¿Qué ocurría al combinar características y dejar que las piezas se agruparan entre sí, sin imponerles la forma del modelo?' } as const;
const familiesChapter = { id: 'familias', title: 'Mapear los parecidos', period: 'Vectores, grupos y vecinos', sources: ['SIMILARES', 'PARCIALES', 'REPARTOS', 'H-003', 'H-009'],
  heading: 'De las pistas separadas a un mapa de semejanzas.',
  intro: 'Describimos cada pieza mediante características observables y comparamos perfiles. Así distinguimos dos preguntas: qué piezas se agrupan entre sí y cuáles se acercan al modelo. Los grupos y los vecinos abren prioridades de estudio; no identifican por sí solos una función histórica.',
  sections: ['Cómo construimos el mapa', 'Cuánto resisten los grupos', 'Vecinos y pistas que se cruzan'],
  bridge: 'El mapa y los vecinos aportan nuevas prioridades, pero no reemplazan la selección anterior. Volvamos a sus cinco piezas: ¿qué evidencia las sostiene y qué cambia con estas búsquedas?' } as const;
export const chapters = [modelChapter, complementaryChapters[1], complementaryChapters[0], patternChapter, repartitionChapter, familiesChapter,
  complementaryChapters[2], complementaryChapters[3], complementaryChapters[4], complementaryChapters[5],
  complementaryChapters[6], scopeChapter, complementaryChapters[7]] as const;
export const presentationRoute = ['modelo', 'auditoria', 'patrones', 'alcance'] as const;
export type Chapter = (typeof chapters)[number];

/** El recorrido breve conserva sus cuatro pasos y su propio cierre. */
export function chapterForView(chapter: Chapter, brief: boolean) {
  if (!brief) return chapter;
  if (chapter.id === 'auditoria') return { ...chapter,
    bridge: 'Con los datos y sus límites definidos, podemos contrastar cada relación del modelo por separado.' };
  if (chapter.id === 'patrones') return { ...chapter,
    bridge: 'Habíamos encontrado relaciones que resistían sus controles. ¿Aparecían juntas en las mismas piezas y qué nos permitían decir sobre ellas?' };
  if (chapter.id === 'alcance') return { ...chapter, title: 'Resultados y conclusiones', period: 'Qué encontramos y qué falta',
    bridge: 'El recorrido breve termina con relaciones verificables y límites explícitos. Puedes abrir el recorrido completo para inspeccionar las piezas, las operaciones y las redes que respaldan este balance.' };
  return chapter;
}
export type JourneyData = { taxonomy: Record<string, string>[]; artifacts: Record<string, string>[]; candidates: Record<string, string>[]; physics: Record<string, string>[]; bootcamp: Record<string, string>[]; physics_audit: Record<string, string>[]; color_checks: Record<string,string>[] };

/** Recorrido editorial basado en las rondas documentadas, no en fechas inventadas.
 * Los hallazgos consolidados pueden incorporar revisiones de rondas posteriores.
 */
export const chapters = [
  { id: 'huanuco', title: 'Partir de Huánuco', period: 'Rondas 1–2', sources: ['H-001'],
    heading: '¿La misma forma de llevar las cuentas?', intro: 'Empezamos con una idea: si las seis categorías locales del modelo de Huánuco se repetían, quizá podríamos reconocerlas en otros quipus. Primero buscamos el parecido. Después pusimos a prueba esa interpretación.',
    sections: ['El punto de partida', 'Los parecidos', 'La prueba del orden', 'Otra explicación', 'Lo que cambió'],
    bridge: 'El parecido no bastaba. Antes de buscar más señales, necesitábamos saber qué datos eran fiables.' },
  { id: 'auditoria', title: 'Revisar los datos', period: 'Rondas 2–3', sources: ['H-002'],
    heading: '¿Y si la pista era una rotura?', intro: 'Algunos quipus parecían estar llenos de cantidades redondas. Fuimos a las fichas más detalladas y encontramos cuerdas rotas, lecturas dudosas y distancias mal interpretadas. La búsqueda tenía que empezar por una auditoría.',
    sections: ['Comparar lo comparable', 'La pista engañosa', 'Qué conservamos'],
    bridge: 'Con los artefactos identificados, cambiamos de pregunta: ¿qué ocurría si varias señales coincidían en una misma pieza?' },
  { id: 'candidatos', title: 'Reunir las señales', period: 'Ronda 3', sources: ['H-003', 'H-004'],
    heading: 'Una señal llama la atención. Varias merecen una visita.', intro: 'Dejamos de buscar una copia exacta de Huánuco. Combinamos cantidades, separaciones, cuerdas hijas, escala y dirección de los nudos para priorizar piezas que merecían una inspección más cercana.',
    sections: ['La selección', 'Una decisión cambia la evidencia', 'Mirar la construcción'],
    bridge: 'Los candidatos nos llevaron a mirar dentro de cada quipu: ¿había cantidades que resumían otras?' },
  { id: 'cuentas', title: 'Seguir las cuentas', period: 'Rondas 3–4', sources: ['H-004', 'H-005'],
    heading: 'Del parecido a una cuenta comprobable.', intro: 'La inspección interna de QU0184 reveló una cabecera cercana a la suma de sus cuerdas hijas. Después seguimos un vínculo físico hacia tres quipus de Leymebamba. Compartir un atado, sin embargo, no demostraba que sus cuentas se sumaran entre sí.',
    sections: ['Una cabecera y sus detalles', 'Tres quipus atados', 'Hasta dónde llega la relación'],
    bridge: 'Había mecanismos distintos. Ampliamos la búsqueda a operaciones, colores y estructuras repetidas en todo el corpus.' },
  { id: 'corpus', title: 'Ampliar la búsqueda', period: 'Ronda 5', sources: ['H-006', 'H-007', 'H-008', 'H-009'],
    heading: '¿Qué reglas aparecían sin imponer el molde?', intro: 'Buscamos restas repetidas, cuentas que cerraran, funciones del color y perfiles que reaparecieran entre grupos. También comprobamos si agrupar automáticamente los quipus producía familias fiables.',
    sections: ['La misma resta', 'Una cuenta casi exacta', 'Color y posición', 'Plantillas, no familias inventadas'],
    bridge: 'Las regularidades nuevas nos hicieron volver a las hipótesis de Huánuco con controles más exigentes.' },
  { id: 'contrastes', title: 'Volver a contrastar', period: 'Ronda 6 · A–C', sources: ['H-010', 'H-011'],
    heading: 'Volvimos al modelo. También a nuestras dudas.', intro: 'Revisamos pares iguales, razones fijas, cuerdas sin nudos y el supuesto papel del color azul. Después distinguimos patrones que se repetían en distintos conjuntos de los que dependían del sitio, del registro o del tipo de nudo.',
    sections: ['Qué resistió', 'Qué no pudimos generalizar', 'El control cambia la lectura'],
    bridge: 'Algunas relaciones parecían extenderse más allá de una sola pieza. La siguiente prueba fue buscar redes de cuentas.' },
  { id: 'redes', title: 'Conectar los registros', period: 'Ronda 6 · D', sources: ['H-012', 'H-006', 'H-009'],
    heading: 'Un quipu puede continuar en otro.', intro: 'Construimos un detector de consolidación entre piezas y lo contrastamos con pares y tríos de otros sitios. Redescubrió la red conocida de Puruchuco y señaló una segunda cadena de cuentas en Incahuasi.',
    sections: ['De los detalles al resumen', 'Copias entre colecciones', 'Qué hacían las plantillas'],
    bridge: 'El último paso fue endurecer las pruebas: comprobar adyacencia, corregir búsquedas múltiples y evitar razonamientos circulares.' },
  { id: 'revalidacion', title: 'Revalidar lo encontrado', period: 'Consolidación', sources: ['H-013', 'H-014', 'H-015'],
    heading: 'Una última vuelta a la evidencia.', intro: 'Las revisiones finales precisaron qué cuerdas eran vecinas, qué árboles seguían siendo excepcionales tras buscar en muchas piezas y qué mediciones físicas aportaban evidencia independiente. Algunas afirmaciones se sostuvieron; otras se limitaron.',
    sections: ['Seis posiciones, otro perfil', 'Una cuerda y sus hijas', 'La evidencia material', 'Lo que queda abierto'],
    bridge: 'El recorrido termina en relaciones verificables y límites explícitos. El significado de las categorías sigue siendo una pregunta abierta.' },
] as const;
export type Chapter = (typeof chapters)[number];
export type JourneyData = { taxonomy: Record<string, string>[]; artifacts: Record<string, string>[]; candidates: Record<string, string>[]; physics: Record<string, string>[] };

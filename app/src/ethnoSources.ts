/** Metadatos de la presentación histórica (2dae5b9); no importa dictámenes ni cálculos jp*. */
export type EthnoSource = { id:string; family:string; title:string; simple:string; historicalClaim:string; citation:string; testimony:string; context:string };
export type EthnoContext = { title:string; when:string; text:string[]; limit:string; citation:string };
export const ethnoSources: EthnoSource[] = [
  {
    "id": "A1",
    "family": "Operaciones",
    "title": "Repartían en pares iguales",
    "simple": "Dos cuerdas vecinas llevan el mismo número, y pasa con varias cantidades.",
    "historicalClaim": "La lista de Huánuco va de par en par: 400 y 400, 150 y 150, 200 y 200, 500 y 500.",
    "citation": "Visita de 1549, en Ortiz de Zúñiga 1967, pp. 305-307",
    "testimony": "Directo",
    "context": "lista"
  },
  {
    "id": "A2",
    "family": "Operaciones",
    "title": "La cuerda superior suma a su grupo",
    "simple": "La cuerda que sube vale justo lo que suman las de abajo.",
    "historicalClaim": "Xulca Cóndor describe jefes de mil, cien y diez que «tenían cuenta» unos con otros. Que eso fuera sumar es interpretación nuestra.",
    "citation": "Ortiz de Zúñiga [1562] 1967, p. 35",
    "testimony": "Directo",
    "context": "cuentas"
  },
  {
    "id": "A7",
    "family": "Operaciones",
    "title": "Un quipu resume a otro (Puruchuco)",
    "simple": "Un quipu contiene los totales de otro quipu.",
    "historicalClaim": "Juan Xulca describe el reparto de la guaranga a cada pachaca; en el pueblo de Queros cada principal tenía «quipo por sí».",
    "citation": "Ortiz de Zúñiga [1562] 1967, pp. 47 y 201",
    "testimony": "Directo",
    "context": "cuentas"
  },
  {
    "id": "A8",
    "family": "Operaciones",
    "title": "Cadena de resúmenes en Incahuasi",
    "simple": "Los totales de un quipu reaparecen en otro del mismo sitio.",
    "historicalClaim": "La misma cadena de jefes por niveles. El vínculo con las sumas es interpretación nuestra.",
    "citation": "Ortiz de Zúñiga [1562] 1967, pp. 35 y 47",
    "testimony": "Directo",
    "context": "cuentas"
  },
  {
    "id": "A10",
    "family": "Operaciones",
    "title": "Cuadro con totales por columna",
    "simple": "Un cuadro donde la primera fila suma las otras tres.",
    "historicalClaim": "Consolidar varias cuentas en una: el de la guaranga tiene cuenta con los de cada pachaca.",
    "citation": "Ortiz de Zúñiga [1562] 1967, pp. 35 y 47",
    "testimony": "Directo",
    "context": "cuentas"
  },
  {
    "id": "A13",
    "family": "Operaciones",
    "title": "La cuerda madre suma a sus hijas",
    "simple": "La cuerda madre vale lo que suman sus hijas.",
    "historicalClaim": "Consolidar varias cuentas en una: la estructura por niveles del testimonio de Xulca Cóndor.",
    "citation": "Ortiz de Zúñiga [1562] 1967, p. 35",
    "testimony": "Directo",
    "context": "cuentas"
  },
  {
    "id": "A11",
    "family": "Operaciones",
    "title": "Cabecera que totaliza sus subsidiarias",
    "simple": "Una cuerda grande totaliza a sus colgantes del mismo color.",
    "historicalClaim": "Consolidar varias cuentas en una, como en los testimonios de 1562.",
    "citation": "Ortiz de Zúñiga [1562] 1967, p. 35",
    "testimony": "Directo",
    "context": "cuentas"
  },
  {
    "id": "A12",
    "family": "Operaciones",
    "title": "Cuerdas R que resumen grupos V",
    "simple": "Unas cuerdas atadas de un modo resumen a grupos atados del otro.",
    "historicalClaim": "Consolidar varias cuentas en una, como en los testimonios de 1562.",
    "citation": "Ortiz de Zúñiga [1562] 1967, p. 35",
    "testimony": "Directo",
    "context": "cuentas"
  },
  {
    "id": "A5",
    "family": "Operaciones",
    "title": "Copiaban para comprobar (Lima y Gotemburgo)",
    "simple": "Dos quipus, en dos continentes, con los mismos números en el mismo orden.",
    "historicalClaim": "En Chucuito (Titicaca), en 1567, los quipus de las dos mitades se cotejan: cada una guarda su copia.",
    "citation": "Díez de San Miguel [1567], en Julien 1988, nota 2 y p. 261",
    "testimony": "Análogo",
    "context": "copia"
  },
  {
    "id": "A6",
    "family": "Operaciones",
    "title": "Las copias aparecen en el mismo sitio",
    "simple": "Los quipus casi iguales suelen venir del mismo lugar.",
    "historicalClaim": "La copia servía para controlar al otro contador de la misma provincia.",
    "citation": "Julien 1988, nota 2 y p. 261",
    "testimony": "Análogo",
    "context": "copia"
  },
  {
    "id": "A14",
    "family": "Operaciones",
    "title": "Una misma proporción se repite entre grupos",
    "simple": "Grupos de distinto tamaño reparten con la misma proporción.",
    "historicalClaim": "En el Titicaca, mineros y ropa se repartieron según los porcentajes del censo inca (Julien). Las correlaciones 0,9965 y 0,9878 son cálculo nuestro.",
    "citation": "Julien 1988, tabla 3",
    "testimony": "Análogo",
    "context": "tasa"
  },
  {
    "id": "A9",
    "family": "Operaciones",
    "title": "Se descuenta siempre la misma cuota",
    "simple": "Siempre se resta la misma cantidad.",
    "historicalClaim": "No hallamos un documento de Huánuco que describa un descuento fijo.",
    "citation": "Antecedente arqueológico: Urton y Chu 2015, Incahuasi",
    "testimony": "Sin documento",
    "context": "sin"
  },
  {
    "id": "A16",
    "family": "Operaciones",
    "title": "Los grupos vecinos se parecen en tamaño",
    "simple": "Un grupo grande suele estar junto a otro grande.",
    "historicalClaim": "Compatible con series ordenadas (lugares, fechas o rangos), pero ningún documento lo describe.",
    "citation": "",
    "testimony": "Sin documento",
    "context": "sin"
  },
  {
    "id": "A15",
    "family": "Operaciones",
    "title": "Alternancia de dos cantidades (ABAB)",
    "simple": "Dos cantidades se turnan: A, B, A, B.",
    "historicalClaim": "No hallamos documento.",
    "citation": "",
    "testimony": "Sin documento",
    "context": "sin"
  },
  {
    "id": "A4",
    "family": "Operaciones",
    "title": "Cada posición de un grupo de seis tiene su papel",
    "simple": "Cada puesto dentro de un grupo de seis suele tener su tamaño.",
    "historicalClaim": "Las listas de Huánuco repiten los cultivos casi en el mismo orden: hay categorías con puesto fijo.",
    "citation": "Bird, en Ortiz de Zúñiga 1967, p. 365",
    "testimony": "Directo",
    "context": "orden"
  },
  {
    "id": "A3",
    "family": "Operaciones",
    "title": "Las sumas prefieren grupos de seis",
    "simple": "Las cuerdas que suman preferirían grupos de seis.",
    "historicalClaim": "Las seis categorías son propuesta de la reconstrucción moderna del quipu de Huánuco.",
    "citation": "Modelo oficial de la hackatón",
    "testimony": "Modelo",
    "context": "modelo"
  },
  {
    "id": "B1",
    "family": "Código",
    "title": "El color cambia donde cambia el grupo",
    "simple": "Cuando empieza otro grupo, cambia el color.",
    "historicalClaim": "Las crónicas hablan de colores, pero no hallamos este uso en lo leído.",
    "citation": "",
    "testimony": "Sin documento",
    "context": "sin"
  },
  {
    "id": "B5",
    "family": "Código",
    "title": "El color va unido al modo de atar la cuerda",
    "simple": "Cada color tiende a atarse de un mismo modo.",
    "historicalClaim": "No hallamos documento que describa el atado.",
    "citation": "",
    "testimony": "Sin documento",
    "context": "sin"
  },
  {
    "id": "B6",
    "family": "Código",
    "title": "El color va unido a la dirección del nudo",
    "simple": "Cada color tiende a anudarse hacia un lado.",
    "historicalClaim": "No hallamos documento que describa la dirección del nudo.",
    "citation": "",
    "testimony": "Sin documento",
    "context": "sin"
  },
  {
    "id": "B4",
    "family": "Código",
    "title": "El pardo oscuro marca las subsidiarias",
    "simple": "Las cuerdas que cuelgan de otras tienden al pardo oscuro.",
    "historicalClaim": "No hallamos documento.",
    "citation": "",
    "testimony": "Sin documento",
    "context": "sin"
  },
  {
    "id": "B9",
    "family": "Código",
    "title": "La sierra mezcla los atados; la costa no",
    "simple": "En la sierra se mezclan dos modos de atar; en la costa, no.",
    "historicalClaim": "No hallamos documento. Las provincias podían tener escuelas distintas.",
    "citation": "",
    "testimony": "Sin documento",
    "context": "sin"
  },
  {
    "id": "B7",
    "family": "Código",
    "title": "Las cuerdas sin nudos marcan el borde",
    "simple": "Las cuerdas sin nudos están al borde del grupo.",
    "historicalClaim": "La reconstrucción moderna usa espacios y cuerdas vacías como separadores.",
    "citation": "Modelo oficial de la hackatón",
    "testimony": "Modelo",
    "context": "modelo"
  },
  {
    "id": "B2",
    "family": "Código",
    "title": "El blanco abre el grupo",
    "simple": "El blanco suele ir primero.",
    "historicalClaim": "La reconstrucción moderna asigna colores a categorías.",
    "citation": "Modelo oficial de la hackatón",
    "testimony": "Modelo",
    "context": "modelo"
  },
  {
    "id": "B3",
    "family": "Código",
    "title": "El color compuesto cierra el grupo",
    "simple": "El color mezclado suele ir al final.",
    "historicalClaim": "No hallamos documento.",
    "citation": "",
    "testimony": "Sin documento",
    "context": "sin"
  },
  {
    "id": "B8",
    "family": "Código",
    "title": "Mismo color, misma cuota",
    "simple": "Vecinas del mismo color llevan el mismo número.",
    "historicalClaim": "La reconstrucción moderna supone color por categoría.",
    "citation": "Modelo oficial de la hackatón",
    "testimony": "Modelo",
    "context": "modelo"
  },
  {
    "id": "C2",
    "family": "Fabricación",
    "title": "Las decenas van más arriba que las unidades",
    "simple": "Las decenas se anudan más arriba que las unidades.",
    "historicalClaim": "La lectura decimal por altura es moderna (Locke 1912); Julien la da por supuesta al reconstruir la lista.",
    "citation": "Locke 1912; Julien 1988",
    "testimony": "Modelo",
    "context": "modelo"
  },
  {
    "id": "C1",
    "family": "Fabricación",
    "title": "Las cuerdas se cortaban iguales antes de anudar",
    "simple": "Las cuerdas con nudos son más cortas.",
    "historicalClaim": "No hallamos documento.",
    "citation": "",
    "testimony": "Sin documento",
    "context": "sin"
  },
  {
    "id": "M2",
    "family": "Modelo de Huánuco",
    "title": "Los totales van de mayor a menor",
    "simple": "Los grupos van del mayor al menor.",
    "historicalClaim": "Calancha cuenta que las cosas iban «empezando de las de más calidad».",
    "citation": "Calancha [1639], en Murra 1983, nota 15 (p. 92)",
    "testimony": "Análogo",
    "context": "rango"
  },
  {
    "id": "M1",
    "family": "Modelo de Huánuco",
    "title": "Las seis categorías, con sus proporciones",
    "simple": "Aparecen las seis categorías, en el orden del modelo.",
    "historicalClaim": "Las seis categorías son propuesta moderna; la lista de 1549 no las enuncia.",
    "citation": "Modelo oficial de la hackatón",
    "testimony": "Modelo",
    "context": "modelo"
  },
  {
    "id": "M3",
    "family": "Modelo de Huánuco",
    "title": "El quipu se parte en dos mitades iguales",
    "simple": "El quipu se parte en dos mitades iguales.",
    "historicalClaim": "La bipartición es propuesta moderna, apoyada en la dualidad andina.",
    "citation": "Modelo oficial de la hackatón",
    "testimony": "Modelo",
    "context": "modelo"
  },
  {
    "id": "M5",
    "family": "Modelo de Huánuco",
    "title": "Razones 2 a 1 y 10 a 1 entre vecinas",
    "simple": "Una cuerda vale el doble, o diez veces, que su vecina.",
    "historicalClaim": "Las cuotas 120 y 60 del modelo están en razón 2 a 1.",
    "citation": "Modelo oficial de la hackatón",
    "testimony": "Modelo",
    "context": "modelo"
  },
  {
    "id": "M4",
    "family": "Modelo de Huánuco",
    "title": "El quipu cierra con un par igual",
    "simple": "El quipu termina con dos números iguales.",
    "historicalClaim": "La lista de 1549 termina en 500 y 500.",
    "citation": "Ortiz de Zúñiga 1967, pp. 305-307",
    "testimony": "Directo",
    "context": "lista"
  },
  {
    "id": "M6",
    "family": "Modelo de Huánuco",
    "title": "La forma completa de Huánuco",
    "simple": "Algún quipu se parece, entero, al de Huánuco.",
    "historicalClaim": "La lista de 1549 es el original que se buscó.",
    "citation": "Ortiz de Zúñiga 1967, pp. 305-307",
    "testimony": "Directo",
    "context": "lista"
  },
  {
    "id": "M8",
    "family": "Modelo de Huánuco",
    "title": "Una copia literal, aunque sea parcial",
    "simple": "Algún quipu repite los números de Huánuco.",
    "historicalClaim": "La lista de 1549 es el original que se buscó.",
    "citation": "Ortiz de Zúñiga 1967, pp. 305-307",
    "testimony": "Directo",
    "context": "lista"
  },
  {
    "id": "R1",
    "family": "Reportado por el equipo",
    "title": "Top 5 de planificación encabezado por QU0552",
    "simple": "Cinco quipus reúnen los rasgos del modelo.",
    "historicalClaim": "El género «planificación» sale de la comparación con la lista de 1549.",
    "citation": "H-003",
    "testimony": "Modelo",
    "context": "modelo"
  },
  {
    "id": "R2",
    "family": "Reportado por el equipo",
    "title": "Tercios en QU0552 (333 y 667)",
    "simple": "Todas las cifras raras de un quipu son tercios.",
    "historicalClaim": "No hallamos documento.",
    "citation": "",
    "testimony": "Sin documento",
    "context": "sin"
  },
  {
    "id": "R3",
    "family": "Reportado por el equipo",
    "title": "El sitio influye en la forma del quipu",
    "simple": "Los quipus de un mismo lugar se parecen.",
    "historicalClaim": "No hallamos documento.",
    "citation": "",
    "testimony": "Sin documento",
    "context": "sin"
  },
  {
    "id": "R4",
    "family": "Reportado por el equipo",
    "title": "Primer dígito y redondez: planificación o ejecución",
    "simple": "Huánuco usa cifras redondas; los quipus de la costa, no.",
    "historicalClaim": "Julien distingue las cifras asignadas de las efectivamente entregadas.",
    "citation": "Julien 1988",
    "testimony": "Análogo",
    "context": "plan"
  },
  {
    "id": "R5",
    "family": "Reportado por el equipo",
    "title": "Paquete atado de Leymebamba",
    "simple": "Los quipus atados juntos se suman entre sí.",
    "historicalClaim": "No hallamos documento.",
    "citation": "",
    "testimony": "Sin documento",
    "context": "sin"
  },
  {
    "id": "R6",
    "family": "Reportado por el equipo",
    "title": "Familias naturales de quipus",
    "simple": "Los quipus se agrupan solos en familias.",
    "historicalClaim": "No hallamos documento.",
    "citation": "",
    "testimony": "Sin documento",
    "context": "sin"
  },
  {
    "id": "R7",
    "family": "Reportado por el equipo",
    "title": "Par o impar según la dirección del nudo",
    "simple": "El lado del nudo distingue pares e impares.",
    "historicalClaim": "Se probó como marca de las mitades Hanan y Hurin, idea moderna.",
    "citation": "",
    "testimony": "Modelo",
    "context": "modelo"
  },
  {
    "id": "R8",
    "family": "Reportado por el equipo",
    "title": "Alternancia de dos colores de periodo seis",
    "simple": "Seis colores que se repiten en ciclo.",
    "historicalClaim": "Seis categorías de la reconstrucción.",
    "citation": "Modelo oficial",
    "testimony": "Modelo",
    "context": "modelo"
  },
  {
    "id": "R9",
    "family": "Reportado por el equipo",
    "title": "Las categorías en forma de U",
    "simple": "El quipu empieza y termina igual.",
    "historicalClaim": "Estructura de la reconstrucción.",
    "citation": "Modelo oficial",
    "testimony": "Modelo",
    "context": "modelo"
  },
  {
    "id": "N1",
    "family": "Formas del modelo (H-016 y H-017)",
    "title": "Tres cantidades iguales seguidas",
    "simple": "Tres cuerdas vecinas llevan el mismo número.",
    "historicalClaim": "La lista que dictó Paucar Guaman",
    "citation": "",
    "testimony": "Directo",
    "context": "lista"
  },
  {
    "id": "N2",
    "family": "Formas del modelo (H-016 y H-017)",
    "title": "Tres iguales y una mayor",
    "simple": "Tres cuerdas iguales seguidas de una más grande.",
    "historicalClaim": "La lista que dictó Paucar Guaman",
    "citation": "",
    "testimony": "Directo",
    "context": "lista"
  },
  {
    "id": "N3",
    "family": "Formas del modelo (H-016 y H-017)",
    "title": "Tres parejas seguidas",
    "simple": "Tres pares de cuerdas iguales, uno tras otro.",
    "historicalClaim": "La lista que dictó Paucar Guaman",
    "citation": "",
    "testimony": "Directo",
    "context": "lista"
  },
  {
    "id": "N4",
    "family": "Formas del modelo (H-016 y H-017)",
    "title": "Una pareja en el extremo",
    "simple": "El quipu empieza o termina con dos cantidades parecidas.",
    "historicalClaim": "La lista que dictó Paucar Guaman",
    "citation": "",
    "testimony": "Directo",
    "context": "lista"
  },
  {
    "id": "N5",
    "family": "Formas del modelo (H-016 y H-017)",
    "title": "El orden de los seis tamaños",
    "simple": "Seis grupos seguidos, con los tamaños en el orden del modelo.",
    "historicalClaim": "Una propuesta moderna, no un testimonio",
    "citation": "",
    "testimony": "Modelo",
    "context": "modelo"
  },
  {
    "id": "N6",
    "family": "Formas del modelo (H-016 y H-017)",
    "title": "Varias formas del modelo en un mismo quipu",
    "simple": "Un mismo quipu reúne tres o más formas.",
    "historicalClaim": "Una propuesta moderna, no un testimonio",
    "citation": "",
    "testimony": "Modelo",
    "context": "modelo"
  },
  {
    "id": "N7",
    "family": "Formas del modelo (H-016 y H-017)",
    "title": "Extractores: 120, 60, 120, 60",
    "simple": "Una cuerda vale el doble que la otra, dos veces.",
    "historicalClaim": "Una propuesta moderna, no un testimonio",
    "citation": "",
    "testimony": "Modelo",
    "context": "modelo"
  },
  {
    "id": "N8",
    "family": "Formas del modelo (H-016 y H-017)",
    "title": "Tejedores: diez a uno",
    "simple": "Una cuerda vale diez veces la otra.",
    "historicalClaim": "La lista que dictó Paucar Guaman",
    "citation": "",
    "testimony": "Directo",
    "context": "lista"
  },
  {
    "id": "N9",
    "family": "Formas del modelo (H-016 y H-017)",
    "title": "Pastores: una hija de la sexta parte",
    "simple": "Una cuerda colgante vale la sexta parte de su madre.",
    "historicalClaim": "Una propuesta moderna, no un testimonio",
    "citation": "",
    "testimony": "Modelo",
    "context": "modelo"
  },
  {
    "id": "N10",
    "family": "Formas del modelo (H-016 y H-017)",
    "title": "Pares iguales en dos colores",
    "simple": "Las cuerdas pareadas usan hilos de dos colores.",
    "historicalClaim": "Una propuesta moderna, no un testimonio",
    "citation": "",
    "testimony": "Modelo",
    "context": "modelo"
  },
  {
    "id": "N11",
    "family": "Formas del modelo (H-016 y H-017)",
    "title": "La costa no tiene la pareja final",
    "simple": "La pareja final sería cosa de la sierra.",
    "historicalClaim": "El plan y lo ejecutado",
    "citation": "",
    "testimony": "Análogo",
    "context": "plan"
  },
  {
    "id": "P1",
    "family": "Formas del modelo (H-016 y H-017)",
    "title": "QU0168: dos bloques de 1 000 repartidos",
    "simple": "Dos bloques suman 1 000 y se reparten en porcentajes sencillos.",
    "historicalClaim": "Una propuesta moderna, no un testimonio",
    "citation": "",
    "testimony": "Modelo",
    "context": "modelo"
  },
  {
    "id": "P2",
    "family": "Formas del modelo (H-016 y H-017)",
    "title": "QU0120: dos bloques casi iguales",
    "simple": "Dos bloques de 1 892 y 2 032, con 29 de 31 cantidades en pasos sencillos.",
    "historicalClaim": "Una propuesta moderna, no un testimonio",
    "citation": "",
    "testimony": "Modelo",
    "context": "modelo"
  },
  {
    "id": "P3",
    "family": "Formas del modelo (H-016 y H-017)",
    "title": "Dos familias de quipus",
    "simple": "Al juntar números y fabricación, 22 quipus se separan del resto: casi todo en decenas y con muchos pares.",
    "historicalClaim": "Aquí no tenemos testigo",
    "citation": "",
    "testimony": "Sin documento",
    "context": "sin"
  },
  {
    "id": "P4",
    "family": "Formas del modelo (H-016 y H-017)",
    "title": "Bloques y repartos, en todo el corpus",
    "simple": "Muchos quipus tendrían dos bloques parecidos con repartos sencillos.",
    "historicalClaim": "Una propuesta moderna, no un testimonio",
    "citation": "",
    "testimony": "Modelo",
    "context": "modelo"
  },
  {
    "id": "P5",
    "family": "Formas del modelo (H-016 y H-017)",
    "title": "Bloques, repartos y formas, juntos",
    "simple": "Además tendrían dentro alguna forma del modelo.",
    "historicalClaim": "Una propuesta moderna, no un testimonio",
    "citation": "",
    "testimony": "Modelo",
    "context": "modelo"
  },
  {
    "id": "N12",
    "family": "Formas del modelo (H-016 y H-017)",
    "title": "Los espacios grandes separan bloques",
    "simple": "Los huecos más anchos dividen el quipu.",
    "historicalClaim": "Una propuesta moderna, no un testimonio",
    "citation": "",
    "testimony": "Modelo",
    "context": "modelo"
  }
];
export const ethnoContexts: Record<string,EthnoContext> = {
  "lista": {
    "title": "La lista que dictó Paucar Guaman",
    "when": "Conchumayo, Huánuco, 12 de agosto de 1549",
    "text": [
      "Los visitadores Juan de Mori y Hernando Alonso Malpartida preguntaron a los jefes chupachu qué servicios daban al Inca. Paucar Guaman y otros jefes respondieron por medio del intérprete Diego, y un escribano anotó la relación: trabajos, con su número de personas.",
      "De las 28 partidas, ocho forman cuatro pares seguidos e iguales: 400 para levantar muros en el Cusco y 400 para sembrar lo que esos comían; 150 para servir a Huayna Cápac y 150 para cuidar el cuerpo de su padre muerto; 200 de guardia en Chachapoyas y 200 en Quito; y al final, 500 que iban a la guerra y 500 que sembraban sin salir de su tierra.",
      "Alejo Rojas, autor del modelo de la hackatón, lee cada par como un total partido en dos mitades. Murra también cree probable que las dos primeras cuerdas (400 y 400) formaran una sola categoría (1983, nota 12). Rojas fecha la cuenta hacia 1490 por el par 150 y 150; Julien no está de acuerdo: dice que no se puede saber cuánto llevaba vigente y que se hizo, o se modificó, tras morir Huayna Cápac (1988, nota 5)."
    ],
    "limit": "No nombra un quipu (lo infieren Murra y Julien) ni habla de colores o espacios. Que fuera un reparto en mitades es lectura moderna. Murra advierte que es difícil saber cuán fidedignos son los datos (1983, p. 82).",
    "citation": "Visita de 1549, en Ortiz de Zúñiga 1967, pp. 305-307; Murra 1983, p. 82 y nota 12; Julien 1988, nota 5. Alejo Rojas, charla «Modelo Huánuco», https://www.youtube.com/watch?v=lzOsmjBCZ-4, min. 5 a 12 y 23 a 25."
  },
  "cuentas": {
    "title": "La cadena de jefes que explicó Xulca Cóndor",
    "when": "Huánuco, 1562",
    "text": [
      "Trece años después, otro visitador, Iñigo Ortiz de Zúñiga, recorre el valle casa por casa. Cristóbal Xulca Cóndor, jefe de los quero, le explica cómo se gobernaban en tiempo del Inca: el Inca mandaba al jefe de las cuatro guarangas «que tuviese cuenta con los otros caciques de cada guaranga»; los de guaranga, con los de las pachacas (cien hogares); y estos, con los de las chungas (diez).",
      "Juan Xulca, otro jefe, cuenta el camino inverso: la carga se repartía de la guaranga a cada pachaca. En el pueblo de Queros, los dos principales tenían cada uno «quipo por sí».",
      "Rojas lo resume así para el quipu: se puede ir de los parciales al total y del total a los parciales, y los dos caminos se comprueban entre sí."
    ],
    "limit": "No dice que sumaran cuentas: «tener cuenta con» puede significar vigilar o hacerse cargo, y el pasaje trata del gobierno y la justicia. Que cada nivel sumara al de abajo es interpretación nuestra.",
    "citation": "Ortiz de Zúñiga [1562] 1967, pp. 35, 47 y 201. Alejo Rojas, charla «Modelo Huánuco», https://www.youtube.com/watch?v=lzOsmjBCZ-4, min. 32."
  },
  "copia": {
    "title": "Las dos copias del Titicaca",
    "when": "Chucuito, junto al lago Titicaca, 1567",
    "text": [
      "En 1567 otro visitador español llega a la provincia de Chucuito. Allí la provincia estaba partida en dos mitades, y cada una guardaba en quipu una copia completa del censo que se hacía en tiempo del Inca.",
      "Julien explica para qué: se guardaba un duplicado en manos de una segunda persona, para evitar que cambiara la interpretación del registro."
    ],
    "limit": "Es de otra provincia, no de Huánuco. No dice que los quipus de Lima y Gotemburgo sean una de esas copias.",
    "citation": "Julien 1988, p. 261 y nota 2 (p. 273), que cita a Díez de San Miguel [1567] 1964, pp. 64 y 74."
  },
  "tasa": {
    "title": "La misma proporción para todos",
    "when": "Lago Titicaca, 1567",
    "text": [
      "Catherine Julien comparó los quipus leídos en el Titicaca. Cada unidad debía de los 500 mineros y de las 1 000 piezas de ropa casi el mismo porcentaje, y ese porcentaje era el suyo en el último censo inca. Por ejemplo, Hurinsaya de Acora: 7,6 %, 7,6 % y 7,65 %.",
      "Con los números de su tabla 3, nosotros calculamos la correlación: 0,9965 entre mineros y ropa, y 0,9878 entre mineros y censo. Esas dos cifras no son de Julien.",
      "Es decir: se fijaba una tasa y se aplicaba a todos según su población. En Huánuco ocurre algo parecido: a las minas de oro iban tres de cada cien."
    ],
    "limit": "No es de Huánuco. El reparto es de 1567, ya colonial, aunque usa el censo inca. El umbral de la prueba (0,987) sale de nuestro cálculo.",
    "citation": "Julien 1988, pp. 262-263 y tabla 3; Ortiz de Zúñiga 1967, pp. 305-306."
  },
  "orden": {
    "title": "El orden que se repetía de pueblo en pueblo",
    "when": "Huánuco, 1562",
    "text": [
      "Al nombrar sus cultivos, los jefes de un pueblo tras otro seguían casi el mismo orden: maíz, papas, oca, ulluco, mashua, quinua y taures (a veces con trigo tras el maíz).",
      "Robert Bird, que estudió la visita, dice que ese orden puede corresponder a una secuencia anudada en un quipu. También lo explica por la forma y la importancia económica de los cultivos."
    ],
    "limit": "Habla de cultivos, no de grupos de seis cuerdas. Bird lo presenta como posibilidad que habría que confirmar en otras regiones.",
    "citation": "Bird, en Ortiz de Zúñiga 1967, p. 365."
  },
  "rango": {
    "title": "De más a menos",
    "when": "Crónica de Calancha, 1639",
    "text": [
      "El cronista Antonio de la Calancha escribe que las cosas iban puestas por su orden, «empezando de las de más calidad y procediendo hasta los menos». John Murra lo cita al hablar del quipu de los Wanka."
    ],
    "limit": "Calidad o rango no es lo mismo que cantidad. No es un testimonio de Huánuco.",
    "citation": "Calancha [1639], lib. I, cap. XIV, p. 90, citado en Murra 1983, nota 15 (p. 92)."
  },
  "modelo": {
    "title": "Una propuesta moderna, no un testimonio",
    "when": "Reconstrucción del quipu de Huánuco, siglo XXI",
    "text": [
      "El documento de 1549 da cantidades y un orden. Lo demás lo añadió la investigación para poder construir un modelo, y su autor lo dice con claridad: los colores los asignó él; la posición del oro y la plata es una decisión suya; el 10 y el 20 son cuerdas añadidas; y el espacio que separa lo estatal de lo local es parte de su propuesta.",
      "Las seis categorías locales (extractores, tejedores, pastores, productores, cazadores y artesanos) son también su lectura. Él sostiene que es un formato estándar inca hallado en otras fuentes; en las que nosotros leímos no lo encontramos."
    ],
    "limit": "No se puede usar como respaldo histórico: si un quipu coincide con un color que eligió un investigador moderno, eso no es evidencia.",
    "citation": "Alejo Rojas, charla «Modelo Huánuco», https://www.youtube.com/watch?v=lzOsmjBCZ-4, min. 14, 17, 18, 29, 42 y 49."
  },
  "plan": {
    "title": "El plan y lo ejecutado",
    "when": "Interpretación de Alejo Rojas",
    "text": [
      "Rojas distingue dos clases de quipu: el de planificación, con lo programado para el año, y el de ejecución, con lo cumplido, que se confrontaban en asambleas anuales.",
      "La lista de Huánuco sería de planificación. Los quipus de los museos, casi todos de Lima e Ica, serían de ejecución. Por eso advierte que no se debe esperar un quipu arqueológico con esos mismos valores."
    ],
    "limit": "Es una interpretación experta, no un testimonio de la época.",
    "citation": "Alejo Rojas, charla «Modelo Huánuco», https://www.youtube.com/watch?v=lzOsmjBCZ-4, min. 51 a 53 (leída en su transcripción automática). Murra 1983, p. 82, menciona grupos costeños excluidos de la guerra."
  },
  "sin": {
    "title": "Aquí no tenemos testigo",
    "when": "",
    "text": [
      "Buscamos en las visitas de 1549 y de 1562, en Julien, Murra, Helmer, Bird y Culagovski, y no hallamos a nadie que describa este rasgo.",
      "El patrón puede ser real: lo dice la estadística. Pero no podemos decir qué significaba, y preferimos no inventarlo."
    ],
    "limit": "Que no lo hayamos hallado no significa que no exista en otra fuente.",
    "citation": "Alcance de lo leído: contexto-historico-huanuco-1549.md, sección 12."
  }
};

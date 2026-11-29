"""Matriz de evidencia: aplica el framework estadistico del equipo y lo une con el respaldo etnohistorico.

El framework es la linea del Escalon 14 de recursos/equipo/notas/guia-estadistica-1-pagina.html (Ricardo Yrupailla Meza):
  1 auditoria   pieza integra en Large, sin los 9 artefactos, NULL distinto de 0
  2 medir       un numero T para el patron
  3 barajar     B barajas (nulo H0) y distancia z; en pruebas por quipu, Wilcoxon y OR de Mantel-Haenszel
  4 decidir     p <= alfa, con alfa = 0,05
  5 corregir    FWER de Holm <= 0,05 (se informa tambien q de Benjamini-Hochberg)
  6 confusores  resiste controles: nulo duro, otro filtro de piezas, region, museo, causa mecanica
Sustentado: pasa los seis. No sustentado: p > 0,05 en los dos filtros. No concluyente: el resto.
En hallazgos de un solo quipu, p se multiplica antes por las M fichas elegibles (Escalon 2).
Los nulos duros y el segundo filtro del paso 6 son un agregado nuestro al framework, en el mismo espiritu.

Uso: python analisis/jp33_matriz_evidencia.py
Lee   analisis/resultados/32_bateria_{estricto,amplio}.json
Crea  historia/evidencia-datos.js, recursos/equipo/referencias/matriz-evidencia.{csv,md}
"""
import csv
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
RAIZ = Path(__file__).resolve().parents[1]
E, A = (json.loads((RAIZ / f"analisis/resultados/32_bateria_{u}.json").read_text(encoding="utf-8")) for u in ("amplio", "estricto"))  # principal: amplio. U = "unfinished", no rota (H-016)
REF = RAIZ / "recursos/equipo/referencias"
D, N_, MOD, SIN = "Directo", "Análogo", "Modelo", "Sin documento"
OZ = "Ortiz de Zúñiga [1562] 1967"
# clave, familia, patron, que se midio, hallazgo, respaldo, contexto, fuente, salvedad, extras
F = [
    ("A1_pares_iguales", "Operaciones", "Repartían en pares iguales", "Quipus con cuerdas vecinas iguales en dos o más cantidades distintas", "H-010",
     D, "La lista de Huánuco va de par en par: 400 y 400, 150 y 150, 200 y 200, 500 y 500.", "Visita de 1549, en Ortiz de Zúñiga 1967, pp. 305-307",
     "Al desordenar solo dentro del grupo el efecto baja a ×1,3: parte del parecido es solo escala común. Por qué iban en pares, la lista no lo explica.", {}),
    ("A2_top_suma", "Operaciones", "La cuerda superior suma a su grupo", "Cuerdas superiores que igualan exactamente la suma del grupo vecino", "H-013",
     D, "Xulca Cóndor describe jefes de mil, cien y diez que «tenían cuenta» unos con otros. Que eso fuera sumar es interpretación nuestra.", f"{OZ}, p. 35",
     "El testimonio describe la rendición de cuentas, no la forma física de la cuerda superior. Locke ya había visto estas sumas en 1912.", {}),
    ("A7_puruchuco", "Operaciones", "Un quipu resume a otro (Puruchuco)", "Columnas de QU0291 que son la suma de tres secciones de QU0292", "H-012",
     D, "Juan Xulca describe el reparto de la guaranga a cada pachaca; en el pueblo de Queros cada principal tenía «quipo por sí».", f"{OZ}, pp. 47 y 201",
     "Publicado por Urton y Brezine (2005): aquí se verifica, no se descubre.", {"previo": 1}),
    ("A8_incahuasi_cadena", "Operaciones", "Cadena de resúmenes en Incahuasi", "Grupos de QU0502 cuyo total reaparece como cuerda en QU0487", "H-012",
     D, "La misma cadena de jefes por niveles. El vínculo con las sumas es interpretación nuestra.", f"{OZ}, pp. 35 y 47",
     "Tolerancia de ±2. Incahuasi está en la costa; el testimonio es de Huánuco.", {}),
    ("A10_balance_QU0131", "Operaciones", "Cuadro con totales por columna", "Columnas de QU0131 donde el primer grupo es la suma de los otros tres", "H-008",
     D, "Consolidar varias cuentas en una: el de la guaranga tiene cuenta con los de cada pachaca.", f"{OZ}, pp. 35 y 47",
     "Un solo quipu, de Ica. La p se multiplica por las 31 fichas elegibles.", {"mult": 31}),
    ("A13_arbol_QU0333", "Operaciones", "La cuerda madre suma a sus hijas", "Cuerdas de QU0333 iguales a la suma de sus subsidiarias", "H-014",
     D, "Consolidar varias cuentas en una: la estructura por niveles del testimonio de Xulca Cóndor.", f"{OZ}, p. 35",
     "Un solo quipu, de Nazca. La p se multiplica por las 186 fichas elegibles.", {"mult": 186}),
    ("A11_cabecera_QU0184", "Operaciones", "Cabecera que totaliza sus subsidiarias", "Error con que las subsidiarias pardas de QU0184 suman la cabecera parda", "H-004",
     D, "Consolidar varias cuentas en una, como en los testimonios de 1562.", f"{OZ}, p. 35",
     "Suma aproximada (error 1,3 %). La p es exacta: se probaron las 100 947 combinaciones. Se multiplica por 145 fichas.", {"mult": 145, "inv": 1}),
    ("A12_resumen_QU0244", "Operaciones", "Cuerdas R que resumen grupos V", "Cuerdas R de QU0244 iguales a la suma de un grupo V", "H-005",
     D, "Consolidar varias cuentas en una, como en los testimonios de 1562.", f"{OZ}, p. 35", "Solo dos coincidencias, en un quipu. La p se multiplica por 66 fichas.", {"mult": 66}),
    ("A5_copia_lima_gotemburgo", "Operaciones", "Copiaban para comprobar (Lima y Gotemburgo)", "Números idénticos en el mismo orden entre QU0048 y QU0346", "H-006",
     N_, "En Chucuito (Titicaca), en 1567, los quipus de las dos mitades se cotejan: cada una guarda su copia.", "Díez de San Miguel [1567], en Julien 1988, nota 2 y p. 261",
     "El documento es de otra provincia. El nulo duro ya descuenta que se eligió el mejor par entre miles.", {}),
    ("A6_copias_mismo_sitio", "Operaciones", "Las copias aparecen en el mismo sitio", "Pares casi idénticos dentro de un sitio, frente a pares entre sitios", "H-006",
     N_, "La copia servía para controlar al otro contador de la misma provincia.", "Julien 1988, nota 2 y p. 261",
     "Conteos de H-006, no recalculados: los pares comparten piezas y no son independientes.", {"rob": "pares no independientes; sin nulo duro"}),
    ("A14_mismas_proporciones", "Operaciones", "Una misma proporción se repite entre grupos", "Quipus con dos grupos distintos de perfil casi idéntico (r ≥ 0,987)", "H-009",
     N_, "En el Titicaca, mineros y ropa se repartieron según los porcentajes del censo inca (Julien). Las correlaciones 0,9965 y 0,9878 son cálculo nuestro.", "Julien 1988, tabla 3",
     "El umbral 0,987 se tomó del documento antes de contar.", {}),
    ("A9_deduccion_fija", "Operaciones", "Se descuenta siempre la misma cuota", "Quipus con cuatro o más tríos «total menos cuota fija» : Incahuasi frente al resto", "H-006",
     SIN, "No hallamos un documento de Huánuco que describa un descuento fijo.", "Antecedente arqueológico: Urton y Chu 2015, Incahuasi",
     "Regularidad de un solo sitio, ya publicada. La p se multiplica por 20 sitios.", {"mult": 20, "previo": 1, "rinf": 1}),
    ("A16_continuidad", "Operaciones", "Los grupos vecinos se parecen en tamaño", "Quipus cuyos totales de grupo consecutivos están correlacionados (p ≤ 0,05)", "H-009",
     SIN, "Compatible con series ordenadas (lugares, fechas o rangos), pero ningún documento lo describe.", "", "No dice qué ordena la serie.", {}),
    ("A15_ABAB", "Operaciones", "Alternancia de dos cantidades (ABAB)", "Cuartetos A-B-A-B dentro de un grupo", "H-014",
     SIN, "No hallamos documento.", "", "", {}),
    ("A4_plantilla_seis", "Operaciones", "Cada posición de un grupo de seis tiene su papel", "Parecido medio (r) entre perfiles de seis posiciones de quipus distintos", "H-013",
     D, "Las listas de Huánuco repiten los cultivos casi en el mismo orden: hay categorías con puesto fijo.", "Bird, en Ortiz de Zúñiga 1967, p. 365",
     "El parecido es débil y baja al contar una pieza por museo. El documento habla de orden de cultivos, no de grupos de seis.", {"corr": 1}),
    ("A3_top_en_seis", "Operaciones", "Las sumas prefieren grupos de seis", "Cuerdas superiores exactas que resumen un grupo de seis cuerdas", "H-013",
     MOD, "Las seis categorías son propuesta de la reconstrucción moderna del quipu de Huánuco.", "Modelo oficial de la hackatón",
     "H-013 informa 69,6 %, pero en esos quipus casi todos los grupos ya son de seis.", {}),
    ("B1_color_cambia_en_borde", "Código", "El color cambia donde cambia el grupo", "Quipus donde el color cambia más en el borde del grupo que dentro", "H-007",
     SIN, "Las crónicas hablan de colores, pero no hallamos este uso en lo leído.", "", "El catalogador moderno pudo usar el color para decidir dónde corta el grupo: riesgo de circularidad.", {"ind": "el grupo pudo definirse por el color"}),
    ("B5_color_anclaje", "Código", "El color va unido al modo de atar la cuerda", "Información compartida entre color y atado R/V dentro de cada quipu", "H-007",
     SIN, "No hallamos documento que describa el atado.", "", "El efecto baja al respetar los bloques, pero no desaparece.", {}),
    ("B6_color_direccion_nudo", "Código", "El color va unido a la dirección del nudo", "Información compartida entre color y nudo S/Z dentro de cada quipu", "H-007",
     SIN, "No hallamos documento que describa la dirección del nudo.", "", "H-011 informa que no se repite en la sierra (z = −0,26): es un rasgo costeño.", {"rob": "no se repite en la sierra (H-011)"}),
    ("B4_oscuro_en_subsidiarias", "Código", "El pardo oscuro marca las subsidiarias", "Quipus con más KB en cuerdas subsidiarias que en las principales", "H-007",
     SIN, "No hallamos documento.", "", "", {}),
    ("B9_anclaje_sierra_costa", "Código", "La sierra mezcla los atados; la costa no", "Quipus con atado mixto: sierra (Leymebamba) frente a costa", "H-011",
     SIN, "No hallamos documento. Las provincias podían tener escuelas distintas.", "", "La sierra es un solo archivo, Leymebamba, catalogado por un solo equipo: sitio y registro no se pueden separar.", {"ind": "un solo sitio y un solo equipo de registro"}),
    ("B7_vacias_en_borde", "Código", "Las cuerdas sin nudos marcan el borde", "Cuerdas vacías en el borde del grupo", "H-010",
     MOD, "La reconstrucción moderna usa espacios y cuerdas vacías como separadores.", "Modelo oficial de la hackatón", "Efecto real pero mínimo: 4 % sobre lo esperado.", {}),
    ("B2_blanco_abre", "Código", "El blanco abre el grupo", "Quipus donde el blanco es más frecuente en la primera cuerda", "H-007",
     MOD, "La reconstrucción moderna asigna colores a categorías.", "Modelo oficial de la hackatón", "No se repite en la sierra.", {}),
    ("B3_compuesto_cierra", "Código", "El color compuesto cierra el grupo", "Quipus con más colores compuestos en la última cuerda", "H-007",
     SIN, "No hallamos documento.", "", "H-011 lo da como panimperial contando cuerdas; contando quipus no supera el azar.", {}),
    ("B8_mismo_color_misma_cuota", "Código", "Mismo color, misma cuota", "Quipus donde dos vecinas del mismo color son más iguales", "H-014",
     MOD, "La reconstrucción moderna supone color por categoría.", "Modelo oficial de la hackatón", "", {}),
    ("C2_altura_decimal", "Fabricación", "Las decenas van más arriba que las unidades", "Quipus donde las decenas están más cerca del cordón que las unidades", "H-015",
     MOD, "La lectura decimal por altura es moderna (Locke 1912); Julien la da por supuesta al reconstruir la lista.", "Locke 1912; Julien 1988", "Conocido desde Locke (1912). Sirve de control: si la batería no lo viera, estaría mal.", {"previo": 1}),
    ("C1_anudadas_mas_cortas", "Fabricación", "Las cuerdas se cortaban iguales antes de anudar", "Quipus donde las cuerdas con nudos son más cortas que las vacías", "H-015",
     SIN, "No hallamos documento.", "", "Anudar acorta cualquier cuerda: el dato es firme, pero no prueba por sí solo el corte previo.", {"ind": "hacer nudos acorta la cuerda"}),
    ("M2_orden_decreciente", "Modelo de Huánuco", "Los totales van de mayor a menor", "Quipus con seis grupos seguidos parecidos al perfil decreciente", "H-001",
     N_, "Calancha cuenta que las cosas iban «empezando de las de más calidad».", "Calancha [1639], en Murra 1983, nota 15 (p. 92)", "Calancha habla de calidad o rango, no de cantidad. No es exclusivo de Huánuco.", {}),
    ("M1_seis_categorias", "Modelo de Huánuco", "Las seis categorías, con sus proporciones", "Quipus con seis grupos seguidos parecidos al perfil de QU1001 (coseno ≥ 0,95)", "H-001",
     MOD, "Las seis categorías son propuesta moderna; la lista de 1549 no las enuncia.", "Modelo oficial de la hackatón", "Queda en el puesto 48 de 360 órdenes posibles. Mide proporciones; el orden se prueba aparte (H-010, H-016).", {}),
    ("M3_mitades_5pct", "Modelo de Huánuco", "El quipu se parte en dos mitades iguales", "Quipus con un corte que divide el total en dos (±5 %)", "H-001",
     MOD, "La bipartición es propuesta moderna, apoyada en la dualidad andina.", "Modelo oficial de la hackatón", "Con ±2 % de tolerancia, o admitiendo algún dato perdido, se desvanece.", {"rob": "con ±2 % p = 0,06"}),
    ("M5_ratios_2_10", "Modelo de Huánuco", "Razones 2 a 1 y 10 a 1 entre vecinas", "Pares de vecinas en razón exacta 2:1 o 10:1", "H-010",
     MOD, "Las cuotas 120 y 60 del modelo están en razón 2 a 1.", "Modelo oficial de la hackatón", "H-010, con otra definición, da p = 0,086.", {}),
    ("M4_cierre_en_par", "Modelo de Huánuco", "El quipu cierra con un par igual", "Quipus cuyas dos últimas cuerdas son iguales", "H-010",
     D, "La lista de 1549 termina en 500 y 500.", "Ortiz de Zúñiga 1967, pp. 305-307", "El documento lo tiene; el corpus no lo repite.", {}),
    ("M6_detector_huanuco", "Modelo de Huánuco", "La forma completa de Huánuco", "Mejor parecido entre las cuerdas de QU1001 y cualquier tramo del corpus", "nuevo",
     D, "La lista de 1549 es el original que se buscó.", "Ortiz de Zúñiga 1967, pp. 305-307", "El control positivo demuestra que el detector funciona.", {"corr": 1}),
    ("M8_copia_literal", "Modelo de Huánuco", "Una copia literal, aunque sea parcial", "Números de QU1001 repetidos en el mismo orden", "nuevo",
     D, "La lista de 1549 es el original que se buscó.", "Ortiz de Zúñiga 1967, pp. 305-307", "", {}),
]
# Reportados por el equipo, no recalculados en la bateria (p y z tal como figuran en el hallazgo).
R = [
    ("Top 5 de planificación encabezado por QU0552", "Convergencia de señales, p global", "H-003", .0127, None, MOD, "El género «planificación» sale de la comparación con la lista de 1549.", "H-003", "Sin la señal S3 la p sube a 0,427."),
    ("Tercios en QU0552 (333 y 667)", "Cuerdas no redondas que son tercios: 16 de 16", "H-003", 7.1e-9, None, SIN, "", "", "Se vio después de mirar el quipu: post hoc. Que 666+667+667 estén juntas da p = 0,11 (analisis/jp30)."),
    ("El sitio influye en la forma del quipu", "PERMANOVA dentro del mismo museo", "H-009", .0155, None, SIN, "", "", "Apoyado en 61 objetos. Asociación global, no firma de un lugar."),
    ("Primer dígito y redondez: planificación o ejecución", "Índice de planificación de QU1001: percentil 99,6", "H-011", .0005, None, N_, "Julien distingue las cifras asignadas de las efectivamente entregadas.", "Julien 1988", "El índice mide redondez; no prueba para qué se usó."),
    ("Paquete atado de Leymebamba", "Vínculos contables entre piezas, p global", "H-005", .435, None, SIN, "", "", ""),
    ("Familias naturales de quipus", "Agrupamiento ciego", "H-009", .33, None, SIN, "", "", "Recoge sobre todo al catalogador."),
    ("Par o impar según la dirección del nudo", "Controlado por tipo de nudo", "H-011", .804, None, MOD, "Se probó como marca de las mitades Hanan y Hurin, idea moderna.", "", "El z = 55,8 inicial era un artefacto mecánico."),
    ("Alternancia de dos colores de periodo seis", "Seriación 1C", "H-001", .988, None, MOD, "Seis categorías de la reconstrucción.", "Modelo oficial", ""),
    ("Las categorías en forma de U", "Apertura y cierre parecidos", "H-010", .687, None, MOD, "Estructura de la reconstrucción.", "Modelo oficial", ""),
]

# Contextos completos para el boton "ver mas"
ROJAS = "Alejo Rojas, charla «Modelo Huánuco», https://www.youtube.com/watch?v=lzOsmjBCZ-4"
CTX = {
    "lista": dict(quien="paucar", titulo="La lista que dictó Paucar Guaman", cuando="Conchumayo, Huánuco, 12 de agosto de 1549", texto=[
        "Los visitadores Juan de Mori y Hernando Alonso Malpartida preguntaron a los jefes chupachu qué servicios daban al Inca. Paucar Guaman y otros jefes respondieron por medio del intérprete Diego, y un escribano anotó la relación: trabajos, con su número de personas.",
        "De las 28 partidas, ocho forman cuatro pares seguidos e iguales: 400 para levantar muros en el Cusco y 400 para sembrar lo que esos comían; 150 para servir a Huayna Cápac y 150 para cuidar el cuerpo de su padre muerto; 200 de guardia en Chachapoyas y 200 en Quito; y al final, 500 que iban a la guerra y 500 que sembraban sin salir de su tierra.",
        "Alejo Rojas, autor del modelo de la hackatón, lee cada par como un total partido en dos mitades. Murra también cree probable que las dos primeras cuerdas (400 y 400) formaran una sola categoría (1983, nota 12). Rojas fecha la cuenta hacia 1490 por el par 150 y 150; Julien no está de acuerdo: dice que no se puede saber cuánto llevaba vigente y que se hizo, o se modificó, tras morir Huayna Cápac (1988, nota 5)."],
        prueba="Que la lista de Huánuco contiene cantidades iguales seguidas.", no="No nombra un quipu (lo infieren Murra y Julien) ni habla de colores o espacios. Que fuera un reparto en mitades es lectura moderna. Murra advierte que es difícil saber cuán fidedignos son los datos (1983, p. 82).",
        fuente="Visita de 1549, en Ortiz de Zúñiga 1967, pp. 305-307; Murra 1983, p. 82 y nota 12; Julien 1988, nota 5. " + ROJAS + ", min. 5 a 12 y 23 a 25."),
    "cuentas": dict(quien="xulca", titulo="La cadena de jefes que explicó Xulca Cóndor", cuando="Huánuco, 1562", texto=[
        "Trece años después, otro visitador, Iñigo Ortiz de Zúñiga, recorre el valle casa por casa. Cristóbal Xulca Cóndor, jefe de los quero, le explica cómo se gobernaban en tiempo del Inca: el Inca mandaba al jefe de las cuatro guarangas «que tuviese cuenta con los otros caciques de cada guaranga»; los de guaranga, con los de las pachacas (cien hogares); y estos, con los de las chungas (diez).",
        "Juan Xulca, otro jefe, cuenta el camino inverso: la carga se repartía de la guaranga a cada pachaca. En el pueblo de Queros, los dos principales tenían cada uno «quipo por sí».",
        "Rojas lo resume así para el quipu: se puede ir de los parciales al total y del total a los parciales, y los dos caminos se comprueban entre sí."],
        prueba="Que había niveles de mil, cien y diez, y que cada jefe respondía por los de abajo.", no="No dice que sumaran cuentas: «tener cuenta con» puede significar vigilar o hacerse cargo, y el pasaje trata del gobierno y la justicia. Que cada nivel sumara al de abajo es interpretación nuestra.",
        fuente="Ortiz de Zúñiga [1562] 1967, pp. 35, 47 y 201. " + ROJAS + ", min. 32."),
    "copia": dict(quien="kollana", titulo="Las dos copias del Titicaca", cuando="Chucuito, junto al lago Titicaca, 1567", texto=[
        "En 1567 otro visitador español llega a la provincia de Chucuito. Allí la provincia estaba partida en dos mitades, y cada una guardaba en quipu una copia completa del censo que se hacía en tiempo del Inca.",
        "Julien explica para qué: se guardaba un duplicado en manos de una segunda persona, para evitar que cambiara la interpretación del registro."],
        prueba="Que existían copias de una misma cuenta en manos de contadores distintos.", no="Es de otra provincia, no de Huánuco. No dice que los quipus de Lima y Gotemburgo sean una de esas copias.",
        fuente="Julien 1988, p. 261 y nota 2 (p. 273), que cita a Díez de San Miguel [1567] 1964, pp. 64 y 74."),
    "tasa": dict(quien="kollana", titulo="La misma proporción para todos", cuando="Lago Titicaca, 1567", texto=[
        "Catherine Julien comparó los quipus leídos en el Titicaca. Cada unidad debía de los 500 mineros y de las 1 000 piezas de ropa casi el mismo porcentaje, y ese porcentaje era el suyo en el último censo inca. Por ejemplo, Hurinsaya de Acora: 7,6 %, 7,6 % y 7,65 %.", "Con los números de su tabla 3, nosotros calculamos la correlación: 0,9965 entre mineros y ropa, y 0,9878 entre mineros y censo. Esas dos cifras no son de Julien.",
        "Es decir: se fijaba una tasa y se aplicaba a todos según su población. En Huánuco ocurre algo parecido: a las minas de oro iban tres de cada cien."],
        prueba="Que una misma proporción se repetía en cuentas distintas.", no="No es de Huánuco. El reparto es de 1567, ya colonial, aunque usa el censo inca. El umbral de la prueba (0,987) sale de nuestro cálculo.",
        fuente="Julien 1988, pp. 262-263 y tabla 3; Ortiz de Zúñiga 1967, pp. 305-306."),
    "orden": dict(quien="anciana", titulo="El orden que se repetía de pueblo en pueblo", cuando="Huánuco, 1562", texto=[
        "Al nombrar sus cultivos, los jefes de un pueblo tras otro seguían casi el mismo orden: maíz, papas, oca, ulluco, mashua, quinua y taures (a veces con trigo tras el maíz).",
        "Robert Bird, que estudió la visita, dice que ese orden puede corresponder a una secuencia anudada en un quipu. También lo explica por la forma y la importancia económica de los cultivos."],
        prueba="Que había categorías con un puesto fijo en la lista.", no="Habla de cultivos, no de grupos de seis cuerdas. Bird lo presenta como posibilidad que habría que confirmar en otras regiones.",
        fuente="Bird, en Ortiz de Zúñiga 1967, p. 365."),
    "rango": dict(quien="anciana", titulo="De más a menos", cuando="Crónica de Calancha, 1639", texto=[
        "El cronista Antonio de la Calancha escribe que las cosas iban puestas por su orden, «empezando de las de más calidad y procediendo hasta los menos». John Murra lo cita al hablar del quipu de los Wanka."],
        prueba="Que un cronista atribuía a los quipus un orden por calidad.", no="Calidad o rango no es lo mismo que cantidad. No es un testimonio de Huánuco.",
        fuente="Calancha [1639], lib. I, cap. XIV, p. 90, citado en Murra 1983, nota 15 (p. 92)."),
    "modelo": dict(quien="", titulo="Una propuesta moderna, no un testimonio", cuando="Reconstrucción del quipu de Huánuco, siglo XXI", texto=[
        "El documento de 1549 da cantidades y un orden. Lo demás lo añadió la investigación para poder construir un modelo, y su autor lo dice con claridad: los colores los asignó él; la posición del oro y la plata es una decisión suya; el 10 y el 20 son cuerdas añadidas; y el espacio que separa lo estatal de lo local es parte de su propuesta.",
        "Las seis categorías locales (extractores, tejedores, pastores, productores, cazadores y artesanos) son también su lectura. Él sostiene que es un formato estándar inca hallado en otras fuentes; en las que nosotros leímos no lo encontramos."],
        prueba="Sirve para formular hipótesis que se pueden poner a prueba.", no="No se puede usar como respaldo histórico: si un quipu coincide con un color que eligió un investigador moderno, eso no es evidencia.",
        fuente=ROJAS + ", min. 14, 17, 18, 29, 42 y 49."),
    "plan": dict(quien="visitador", titulo="El plan y lo ejecutado", cuando="Interpretación de Alejo Rojas", texto=[
        "Rojas distingue dos clases de quipu: el de planificación, con lo programado para el año, y el de ejecución, con lo cumplido, que se confrontaban en asambleas anuales.",
        "La lista de Huánuco sería de planificación. Los quipus de los museos, casi todos de Lima e Ica, serían de ejecución. Por eso advierte que no se debe esperar un quipu arqueológico con esos mismos valores."],
        prueba="Explica por qué el quipu de Huánuco no aparece en el corpus.", no="Es una interpretación experta, no un testimonio de la época.",
        fuente=ROJAS + ", min. 51 a 53 (leída en su transcripción automática). Murra 1983, p. 82, menciona grupos costeños excluidos de la guerra."),
    "sin": dict(quien="", titulo="Aquí no tenemos testigo", cuando="", texto=[
        "Buscamos en las visitas de 1549 y de 1562, en Julien, Murra, Helmer, Bird y Culagovski, y no hallamos a nadie que describa este rasgo.",
        "El patrón puede ser real: lo dice la estadística. Pero no podemos decir qué significaba, y preferimos no inventarlo."],
        prueba="Nada por sí solo.", no="Que no lo hayamos hallado no significa que no exista en otra fuente.", fuente="Alcance de lo leído: contexto-historico-huanuco-1549.md, sección 12."),
}
LLAVE = dict(A1="lista", M4="lista", M6="lista", M8="lista", A2="cuentas", A7="cuentas", A8="cuentas", A10="cuentas", A11="cuentas", A12="cuentas", A13="cuentas",
             A5="copia", A6="copia", A14="tasa", A4="orden", M2="rango", R1="modelo", R4="plan")
# Una frase que se entienda sin saber estadistica
SIMPLE = dict(
    A1="Dos cuerdas vecinas llevan el mismo número, y pasa con varias cantidades.", A2="La cuerda que sube vale justo lo que suman las de abajo.", A7="Un quipu contiene los totales de otro quipu.",
    A8="Los totales de un quipu reaparecen en otro del mismo sitio.", A10="Un cuadro donde la primera fila suma las otras tres.", A13="La cuerda madre vale lo que suman sus hijas.",
    A11="Una cuerda grande totaliza a sus colgantes del mismo color.", A12="Unas cuerdas atadas de un modo resumen a grupos atados del otro.", A5="Dos quipus, en dos continentes, con los mismos números en el mismo orden.",
    A6="Los quipus casi iguales suelen venir del mismo lugar.", A14="Grupos de distinto tamaño reparten con la misma proporción.", A9="Siempre se resta la misma cantidad.", A16="Un grupo grande suele estar junto a otro grande.",
    A15="Dos cantidades se turnan: A, B, A, B.", A4="Cada puesto dentro de un grupo de seis suele tener su tamaño.", A3="Las cuerdas que suman preferirían grupos de seis.", B1="Cuando empieza otro grupo, cambia el color.",
    B5="Cada color tiende a atarse de un mismo modo.", B6="Cada color tiende a anudarse hacia un lado.", B4="Las cuerdas que cuelgan de otras tienden al pardo oscuro.", B9="En la sierra se mezclan dos modos de atar; en la costa, no.",
    B7="Las cuerdas sin nudos están al borde del grupo.", B2="El blanco suele ir primero.", B3="El color mezclado suele ir al final.", B8="Vecinas del mismo color llevan el mismo número.", C2="Las decenas se anudan más arriba que las unidades.",
    C1="Las cuerdas con nudos son más cortas.", M2="Los grupos van del mayor al menor.", M1="Aparecen las seis categorías, en el orden del modelo.", M3="El quipu se parte en dos mitades iguales.", M5="Una cuerda vale el doble, o diez veces, que su vecina.",
    M4="El quipu termina con dos números iguales.", M6="Algún quipu se parece, entero, al de Huánuco.", M8="Algún quipu repite los números de Huánuco.", R1="Cinco quipus reúnen los rasgos del modelo.", R2="Todas las cifras raras de un quipu son tercios.",
    R3="Los quipus de un mismo lugar se parecen.", R4="Huánuco usa cifras redondas; los quipus de la costa, no.", R5="Los quipus atados juntos se suman entre sí.", R6="Los quipus se agrupan solos en familias.", R7="El lado del nudo distingue pares e impares.",
    R8="Seis colores que se repiten en ciclo.", R9="El quipu empieza y termina igual.")
UNI = dict(A1="quipus", A2="sumas exactas", A7="columnas", A8="totales", A10="columnas de 8", A12="cuerdas", A13="cuerdas", A5="números iguales", A14="quipus", A15="veces", A16="quipus",
           M1="quipus", M2="quipus", M3="quipus", M4="quipus", M5="pares", M8="números", A3="cuerdas", B7="cuerdas", B5="de unión", B6="de unión", A4="de parecido", M6="de parecido")
CONF_OK = dict(A5="descontado que se eligió el mejor par entre 4 371", A7="estructura publicada de antemano", A14="el umbral viene del documento", A9="comparado contra todo el resto del corpus")
co = lambda x, d: f"{x:.{d}f}".replace(".", ",")


def pf(p):
    return "menos de 0,000001" if p < 1e-6 else co(p, 6).rstrip("0") if p < 1e-4 else co(p, 4) if p < .01 else co(p, 3)


# H-016 y H-010 corregido (equipo): numeros publicados en datos/resumen_multiplicidad_154.csv y comparacion_referencia_14.csv.
# id, patron, frase, que se midio, real, desordenado, n, p, FWER publicada, p del control duro o None, confusores, supera confusores, respaldo, llave, salvedad
H16 = [
    ("N1", "Tres cantidades iguales seguidas", "Tres cuerdas vecinas llevan el mismo número.", "Quipus con tres vecinas exactamente iguales", 34, 12.5, 296, .0002, .0308,
     "desordenar solo dentro de cada grupo: 24, p = 0,0002", True, D, "lista", "En la lista de 1549 se siguen varias partidas de 40. No identifica artesanos."),
    ("N2", "Tres iguales y una mayor", "Tres cuerdas iguales seguidas de una más grande.", "Quipus con tres vecinas iguales y una mayor (±10 %)", 32, 17.5, 273, .0002, .0308,
     "desordenar solo dentro de cada grupo: 23, p = 0,0066", True, D, "lista", "En la lista: maíz 40, ají 40 y coca 60; para la sal, el modelo toma 40. No identifica productores."),
    ("N3", "Tres parejas seguidas", "Tres pares de cuerdas iguales, uno tras otro.", "Quipus con tres parejas contiguas de distinto tamaño (±20 %)", 17, 5.8, 284, .0002, .0308,
     "desordenar solo dentro de cada grupo: 11, p = 0,042; con ±10 % no supera la corrección", True, D, "lista", "En la lista: 400 y 400, 150 y 150, 200 y 200. Es la forma del comienzo del modelo."),
    ("N4", "Una pareja en el extremo", "El quipu empieza o termina con dos cantidades parecidas.", "Quipus con una pareja igual en un extremo (±10 %)", 32, 18.1, 235, .0002, .0308,
     "desordenar solo dentro de cada grupo: 26, p = 0,053: en el límite", False, D, "lista", "En la lista: 500 y 500. El equipo lo considera compatible; con nuestro control adicional queda en el límite."),
    ("N5", "El orden de los seis tamaños", "Seis grupos seguidos, con los tamaños en el orden del modelo.", "Quipus con un orden parecido al del modelo (Spearman de 0,85 o más)", 27, 8.4, 122, .0005, .036,
     "un orden simple de mayor a menor también cumple ese umbral (0,886); al exigir 0,95 quedan 6 contra 1, y sin cuerdas inacabadas no resiste", False, MOD, "modelo", "Corrige el descarte anterior, que usaba una referencia mal agrupada."),
    ("N6", "Varias formas del modelo en un mismo quipu", "Un mismo quipu reúne tres o más formas.", "Quipus con tres o más de las cinco formas", 10, 3.8, 331, .001, .007,
     "dos de las formas se solapan por definición; con cuatro o más ya no se sostiene (p = 0,16)", False, MOD, "modelo", ""),
    ("N7", "Extractores: 120, 60, 120, 60", "Una cuerda vale el doble que la otra, dos veces.", "Quipus con la razón 2, 1, 2, 1 (±20 %)", 8, 5.4, 273, .16, 1, "", False, MOD, "modelo", ""),
    ("N8", "Tejedores: diez a uno", "Una cuerda vale diez veces la otra.", "Quipus con la razón 10 a 1", 10, 11.6, 320, .772, 1, "", False, D, "lista", "En la lista: 400 tejedores y 40 tintoreros."),
    ("N9", "Pastores: una hija de la sexta parte", "Una cuerda colgante vale la sexta parte de su madre.", "Quipus con la razón 1 a 6 entre hija y madre", 20, 22.2, 187, .808, 1, "", False, MOD, "modelo", ""),
    ("N10", "Pares iguales en dos colores", "Las cuerdas pareadas usan hilos de dos colores.", "Enriquecimiento de hilos bicolores en pares iguales", None, None, None, .179, 1, "en los extremos ocurre lo contrario", False, MOD, "modelo", ""),
    ("N11", "La costa no tiene la pareja final", "La pareja final sería cosa de la sierra.", "Diferencia entre sierra y costa en las formas del modelo", None, None, None, .0642, .449, "solo 19 quipus limpios de la sierra", False, N_, "plan", "Rojas sostiene que en la costa no había esas partidas. En Lima e Ica la pareja sí aparece (24 de 140)."),
    ("P1", "QU0168: dos bloques de 1 000 repartidos", "Dos bloques suman 1 000 y se reparten en porcentajes sencillos.", "Reparto sencillo en dos bloques semejantes de QU0168", None, None, None, .000025, .0072,
     "al mover grupos completos la señal no resiste la corrección (Holm = 1)", False, MOD, "modelo", "Es el candidato más concreto del equipo (H-017). El hueco entre sus bloques no es especial."),
    ("P2", "QU0120: dos bloques casi iguales", "Dos bloques de 1 892 y 2 032, con 29 de 31 cantidades en pasos sencillos.", "Reparto sencillo en dos bloques semejantes de QU0120", None, None, None, .013025, 1,
     "no supera la corrección; al mover grupos completos p = 0,41", False, MOD, "modelo", "Candidato descriptivo (H-017)."),
    ("P3", "Dos familias de quipus", "Al juntar números y fabricación, 22 quipus se separan del resto: casi todo en decenas y con muchos pares.", "Agrupamiento con rasgos de construcción (292 piezas)", None, None, None, .006, .012,
     "posible efecto de los datos que faltan (p = 0,065); sin los rasgos de construcción no hay grupos", False, SIN, "sin", "Reúne a QU0168 y QU0184. No demuestra géneros administrativos. Complementa el agrupamiento de H-009."),
    ("P4", "Bloques y repartos, en todo el corpus", "Muchos quipus tendrían dos bloques parecidos con repartos sencillos.", "Quipus con dos bloques y reparto sencillo", 2, 1.8, 144, .594, 1, "", False, MOD, "modelo", "El agregado no muestra exceso (H-017)."),
    ("P5", "Bloques, repartos y formas, juntos", "Además tendrían dentro alguna forma del modelo.", "Quipus con dos bloques, reparto y forma en el mismo tramo", 1, .7, 144, .713, 1, "", False, MOD, "modelo", "H-017."),
    ("N12", "Los espacios grandes separan bloques", "Los huecos más anchos dividen el quipu.", "Topología según los mayores huecos reales", None, None, None, .126, 1, "solo 15 quipus permiten medirlo", False, MOD, "modelo", "Falta de datos, no refutación."),
]


filas = []
for clave, fam, pat, mide, hall, resp, ctx, fuente, salv, x in F:
    e, a = E[clave], A[clave]
    for u in (e, a):
        u["p"] = u["p"] or 1 / (u["n_perm"] + 1)  # nunca cero: el minimo posible con ese numero de barajas
    du, wil = e.get("duro"), "wil_p" in e
    p, z, p2 = (e["wil_p"], e["wil_z"], a["wil_p"]) if wil else (e["p"], e["z"], a["p"])
    if "resto" in e:
        real, azar, vr, va = f"{e['obs']} de {e['n']}", f"{e['resto']} de {e['n_resto']}", e["obs"] / e["n"], e["resto"] / e["n_resto"]
    elif x.get("inv"):
        real, azar, vr, va = f"error {co(e['obs'], 1)} %", f"error {co(e['media'], 1)} %", e["obs"], e["media"]
    elif x.get("corr"):
        real, azar, vr, va = co(e["obs"], 2), co(max(e["media"], 0), 2), e["obs"], max(e["media"], 0)
    else:
        vr, va = e["obs"], e["media"]
        real, azar = f"{vr:.0f}", co(va, 1) if va < 10 else f"{va:.0f}"
        if wil:
            real, azar = f"{vr:.0f} de {e['n']}", f"{va:.0f}"
    if clave.split("_")[0] in UNI:
        real += " " + UNI[clave.split("_")[0]]
    ind = []
    ind.append(f"p = {pf(p)}" + (" (Wilcoxon)" if wil else " (Fisher exacto)" if "resto" in e else f" ({e['n_perm']} repeticiones)" if e.get("n_perm") else ""))
    if e.get("or_mh"):
        ind.append(f"Odds Ratio = {co(e['or_mh'], 2)}, estratificado por quipu (CMH)")
    if wil:
        ind.append(f"prueba de signos: p = {pf(e['p'])}")
    conf, ok6 = [f"otro filtro de piezas: p = {pf(p2)}"], p2 <= .05
    if du:
        pd = du.get("wil_p", du["p"]) if du.get("n", 99) >= 6 else du["p"]
        conf.append(f"{du['nombre']}: p = {pf(pd)}".replace("al barajar", "al desordenar").replace("barajar", "desordenar"))
        ok6 &= pd <= .05
    if clave.startswith("A8"):
        conf.append("nulo entre sitios de H-012: p = 0,001 (este lo pasa)")
    if x.get("rob") or x.get("ind"):
        conf.append(x.get("rob") or x.get("ind"))
        ok6 = False
    if clave.startswith("B8") and e["p"] > .05:
        conf.append("por quipu (signos) no se sostiene")
        ok6 = False
    if CONF_OK.get(clave.split("_")[0]):
        conf.append(CONF_OK[clave.split("_")[0]])
    filas.append(dict(id=clave.split("_")[0], clave=clave, familia=fam, patron=pat, mide=mide, hallazgo=hall, real=real, azar=azar, vr=vr, va=va, z=z, p=p, p2=p2, m=x.get("mult", 1),
                      indic=ind, conf="; ".join(conf), ok6=bool(ok6), respaldo=resp, contexto=ctx, fuente=fuente, salvedad=salv, reportado=False))
for i, (pat, mide, hall, p, z, resp, ctx, fuente, salv) in enumerate(R, 1):
    filas.append(dict(id=f"R{i}", clave=f"R{i}", familia="Reportado por el equipo", patron=pat, mide=mide, hallazgo=hall, real="", azar="", vr=None, va=None, z=z, p=p, p2=p, m=1,
                      indic=[f"p = {pf(p)} (según {hall})"], conf=salv or "según el hallazgo", ok6=None, respaldo=resp, contexto=ctx or "No hallamos documento.", fuente=fuente, salvedad=salv, reportado=True))
for k, pat, simple, mide, r_, d_, n_, p, fw, conf, ok6, resp, llave, salv in H16:
    filas.append(dict(id=k, clave=k, familia="Formas del modelo (H-016 y H-017)", patron=pat, mide=mide, hallazgo="H-010 y H-016" if k == "N5" else "notas 36 y 37" if k == "P3" else "H-017" if k[0] == "P" else "H-016", real="" if r_ is None else f"{r_} quipus", azar="" if d_ is None else co(d_, 1) if d_ < 10 else f"{d_:.0f}",
                      vr=r_, va=d_, z=None, p=p, p2=p, m=1, indic=[f"p = {pf(p)} ({'1999' if k == 'N5' else '39999' if k in ('P1', 'P2', 'P4', 'P5') else '499' if k == 'P3' else '4999'} repeticiones, según el equipo)"], conf=conf or "no hace falta: no pasa el paso anterior", ok6=ok6, respaldo=resp,
                      contexto=CTX[llave]["titulo"], fuente="", salvedad=salv, reportado=False, pub=fw, simple=simple, ctx=llave))
orden = sorted(filas, key=lambda f: min(1, f["p"] * f["m"]))
acum = 0
for i, f in enumerate(orden):
    acum = max(acum, min(1, min(1, f["p"] * f["m"]) * (len(orden) - i)))
    f["fwer"] = acum
q = 1
for i in range(len(orden) - 1, -1, -1):
    q = min(q, min(1, orden[i]["p"] * orden[i]["m"]) * len(orden) / (i + 1))
    orden[i]["q"] = q
for f in filas:
    f["fwer"] = max(f["fwer"], f.get("pub", 0))
    f["ok4"], f["ok5"] = f["p"] <= .05, f["fwer"] <= .05
    if f["id"] in ("N11", "N12"):
        f["dictamen"], f["motivo"] = "No concluyente", "Hay muy pocos quipus para decidirlo."
    elif f["p"] > .05 and f["p2"] > .05:
        f["dictamen"], f["motivo"] = "No sustentado", "Puede ser casualidad."
    elif f["reportado"]:
        f["dictamen"], f["motivo"] = "No concluyente", "Señal del equipo que falta confirmar con los controles."
    elif f["ok4"] and f["ok5"] and f["ok6"]:
        f["dictamen"], f["motivo"] = "Sustentado", "Pasa todo el framework."
    else:
        f["dictamen"] = "No concluyente"
        f["motivo"] = ("Solo aparece con uno de los dos filtros de piezas." if not f["ok4"] else "Hay otra explicación posible o no resiste un control." if f["ok5"] else
                       f"Al probar {len(filas)} patrones a la vez, uno así puede salir por casualidad." if f["ok6"] else "Ni aguanta la corrección por tantas pruebas ni los controles.")
    f["pasos"] = [
        dict(n="Auditar", ok=True, t="Piezas íntegras, sin los 9 artefactos."),
        dict(n="Medir", ok=True, t=f["mide"] + (f": {f['real']}; con los números desordenados, {f['azar']}." if f["real"] else ".")),
        dict(n="Desordenar", ok=f["ok4"], t="z no informado por el equipo." if f["z"] is None else f"z = {co(f['z'], 2)}: así de lejos queda lo real de la casualidad."),
        dict(n="Decidir", ok=f["ok4"], t="; ".join(f["indic"]) + ". Debe ser 0,05 o menos."),
        dict(n="Corregir", ok=f["ok5"], t=f"FWER (Holm) = {pf(f['fwer'])}; q (BH) = {pf(f['q'])}" + (f"; antes se multiplicó por {f['m']} piezas" if f["m"] > 1 else "") + ". FWER debe ser 0,05 o menos."),
        dict(n="Confusores", ok=f["ok6"], t=f["conf"] + "."),
    ]
    f["simple"] = f.get("simple") or SIMPLE[f["id"]]
    f["ctx"] = f.get("ctx") or LLAVE.get(f["id"], "modelo" if f["respaldo"] == MOD else "sin")

DIC, RES = ("Sustentado", "No concluyente", "No sustentado"), (D, N_, MOD, SIN)
DUROS = dict(N1=.0002, N2=.0066, N3=.0418, N4=.0528, P1=.00705, P2=.41285)  # publicados por el equipo (H-016 y H-017)
for f in filas:
    e = E.get(f["clave"], {})
    du = e.get("duro") or {}
    f["odds"] = e.get("or_mh")
    f["duro"] = DUROS.get(f["id"]) if f["id"] in DUROS else ((du.get("wil_p", du["p"]) if du.get("n", 99) >= 6 else du["p"]) if du else None)
    f["otro"] = f["p2"] if f["clave"] in E else None
    # columna "sin otra explicacion": aparte de los dos controles numericos
    f["limpio"] = None if f["ok6"] is None or f["p"] > .05 else not (f["ok6"] is False and (f["otro"] is None or f["otro"] <= .05) and (f["duro"] is None or f["duro"] <= .05))
cruce = {d: {r: sum(f["dictamen"] == d and f["respaldo"] == r for f in filas) for r in RES} for d in DIC}
salida = dict(generado_por="analisis/jp33_matriz_evidencia.py", universo=dict(principal=E["_universo"], sensibilidad=A["_universo"]), filas=filas, ctx=CTX, cruce=cruce,
              potencia=E["M7_control_positivo"], procedencia=E["M9_procedencia"], detector=E["M6_detector_huanuco"], literal=E["M8_copia_literal"],
              histogramas={k: dict(obs=E[c]["obs"], h=E[c]["hist"], media=E[c]["media"], max=E[c]["max_nulo"], n=E[c]["n_perm"])
                           for k, c in (("repartir", "A1_pares_iguales"), ("sumar", "A2_top_suma"), ("copiar", "A5_copia_lima_gotemburgo"))})
(RAIZ / "historia/evidencia-datos.js").write_text("window.EVIDENCIA=" + json.dumps(salida, ensure_ascii=False) + ";\n", encoding="utf-8", newline="\n")
cab = ["id", "familia", "patron", "simple", "mide", "hallazgo", "real", "azar", "z", "p", "fwer", "q", "conf", "dictamen", "motivo", "respaldo", "contexto", "fuente", "salvedad"]
with open(REF / "matriz-evidencia.csv", "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, cab, extrasaction="ignore")
    w.writeheader()
    w.writerows(filas)
L = ["# Matriz de evidencia", "", "> Generada por [`analisis/jp33_matriz_evidencia.py`](../../../analisis/jp33_matriz_evidencia.py) con el framework de la [guía estadística](../notas/guia-estadistica-1-pagina.html). No editar a mano. Versión visual: [`historia/evidencia.html`](../../../historia/evidencia.html).", "",
     "## Los seis pasos del framework", "", "| Paso | Qué debe superar |", "| --- | --- |", "| 1 Auditar | pieza íntegra, sin los 9 artefactos, NULL ≠ 0 |", "| 2 Medir | un número para el patrón |", "| 3 Desordenar | z: cuanto más lejos de la casualidad, mejor (cerca de 3 ya es rarísimo) |",
     "| 4 Decidir | p ≤ 0,05 |", "| 5 Corregir | FWER (Holm) ≤ 0,05; se informa q (BH) |", "| 6 Confusores | resiste nulo duro, otro filtro, región, museo o causa mecánica |", "",
     "**Sustentado:** pasa los seis. **No concluyente:** falla alguno. **No sustentado:** puede ser casualidad (p > 0,05 en los dos filtros).", "",
     "## Resumen", "", "| | " + " | ".join(RES) + " | Total |", "| --- |" + " ---: |" * 5]
L += [f"| **{d}** | " + " | ".join(str(cruce[d][r]) for r in RES) + f" | {sum(cruce[d].values())} |" for d in DIC]
L += ["", "## Patrones", "", "| Patrón | Real / desordenado | z | p | FWER | q | Dictamen | Por qué | Respaldo | Contexto etnohistórico |", "| --- | --- | ---: | ---: | ---: | ---: | --- | --- | --- | --- |"]
L += [f"| {f['patron']} (`{f['hallazgo']}`) | {f['real']} / {f['azar']} | {'' if f['z'] is None else co(f['z'], 2)} | {pf(f['p'])} | {pf(f['fwer'])} | {pf(f['q'])} | **{f['dictamen']}** | {f['motivo']} {f['conf']}. {f['salvedad']} | {f['respaldo']} | {f['contexto']} {f['fuente']} |" for f in sorted(filas, key=lambda f: DIC.index(f["dictamen"]))]
(REF / "matriz-evidencia.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
for f in filas:
    print(f"{f['id']:4} {f['dictamen']:15} {f['respaldo']:14} z={f['z']} p={f['p']:.2g} fwer={f['fwer']:.2g} q={f['q']:.2g} {f['patron'][:40]:40} | {f['conf'][:150] if not f['ok6'] else ''}")
print(json.dumps(cruce, ensure_ascii=False))

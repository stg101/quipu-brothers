import type { JourneyData } from './journey';

/** Cierre breve: las demostraciones están en el recorrido, no se repiten como informe. */
export default function Conclusions({ data }: { data: JourneyData | null; error?: string }) {
  const passing = data?.bootcamp.filter(row => Number(row.p_holm_joint154_refined) <= .05).length;
  return <div className="closing-verdict">
    <div className="closing-verdict-row"><span>Podemos comprobar</span><div><h3>Sumas y relaciones entre cuentas.</h3><p>En QU0333, 16 de 70 cuerdas padre igualan la suma de sus hijas. En Incahuasi, algunas sumas de una pieza reaparecen en otras.</p></div></div>
    <div className="closing-verdict-row"><span>Se parece al modelo</span><div><h3>Cuatro formas numéricas resisten sus controles.</h3><p>Tríos iguales, trío con una cantidad mayor, tres parejas y pareja en un extremo: {passing ?? '21'} comparaciones positivas de 154. El orden local también da señal tras corregir la referencia: 27 registros frente a 8,4 esperados.</p></div></div>
    <div className="closing-verdict-row"><span>Ampliamos la búsqueda</span><div><h3>Repartos localizados y un mapa de candidatos.</h3><p>QU0168 contiene dos bloques de 1 000; su respaldo cambia según el control. Entre 292 piezas comparables, el agrupamiento con construcción separa perfiles de 270 y 22 piezas. QU0151 es el vecino combinado más próximo a la referencia de 23 servicios; esa lista no sustituye el Top 5.</p><a className="secondary closing-inspect" href="/recorrido.html#repartos">Revisar los repartos y sus controles</a></div></div>
    <div className="closing-verdict-row open"><span>Sigue abierto</span><div><h3>Qué contaban y si compartían la misma función.</h3><p>La forma completa de Huánuco no está demostrada: el orden local no coaparece por encima del azar con las otras cuatro formas. Tampoco los repartos y grupos nuevos demuestran una división estatal/local ni identifican los oficios de las piezas arqueológicas.</p></div></div>
    <a className="secondary closing-inspect" href="#candidatos">Ver las cinco piezas priorizadas para inspección</a>
    <details className="closing-secondary"><summary>Qué descartamos y qué falta medir</summary><p>Las razones de extractores y tejedores, el ajuste pastoral tentativo y el vínculo entre parejas e hilos bicolores no mostraron el exceso corregido buscado. El contraste regional tampoco fue concluyente. Para la jerarquía de separaciones solo hay 15 registros con un mayor hueco único y siete con los dos mayores. La ausencia de una señal no demuestra que esas prácticas nunca existieran.</p></details>
  </div>;
}

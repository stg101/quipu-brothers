import { ControlRange } from './StatisticalCharts';
import { Takeaway } from './Story';

type ErrorLesson = { rule: string; example: string; steps: string[]; error: number; condition?: string };
const format = (v: number, digits = 2) => v.toLocaleString('es', { maximumFractionDigits: digits });
const symmetricPairError = 2 * Math.abs(110 - 100) / (110 + 100);

/** Ejemplos inventados; las métricas se conservan de los módulos 20 y 37. */
export const categoryErrorLessons: Record<string, ErrorLesson> = {
  extractores_2_1_repetido: {
    rule: 'Comparamos cuatro cantidades con la forma 2, 1, 2, 1. Dividimos cada cantidad por su posición en esa forma y medimos cuánto difieren las escalas resultantes. También se prueba el orden inverso.',
    example: '110, 50, 100, 50',
    steps: ['Dividimos por 2, 1, 2, 1: quedan 55, 50, 50, 50.', 'Si la relación fuera exacta, los cuatro resultados serían iguales.', 'Error = (55 ÷ 50 − 1) × 100 = 10 %.'], error: .1,
  },
  tejedores_10_1: {
    rule: 'Comparamos la proporción entre la cantidad mayor y la menor con la proporción buscada de diez a uno.',
    example: '110 y 10',
    steps: ['Proporción observada: 110 ÷ 10 = 11. La buscada es 10.', 'Dividimos la proporción mayor por la menor y restamos 1.', 'Error = (11 ÷ 10 − 1) × 100 = 10 %.'], error: .1,
    condition: 'La fórmula compara proporciones en ambos sentidos. Por eso 90 y 10 dan un 11,11 % de error: (10 ÷ 9 − 1) × 100. El margen no significa sumar o restar un 10 % a cada número.',
  },
  productores_tres_iguales_uno_mayor: {
    rule: 'Medimos cuánto se separan las tres cantidades que deberían ser iguales. La cuarta debe ser mayor; no se exige que valga exactamente una vez y media.',
    example: '100, 105, 110, 150',
    steps: ['En el trío, la cantidad mayor es 110 y la menor, 100.', 'Error del trío = (110 ÷ 100 − 1) × 100 = 10 %.', 'La cuarta, 150, cumple también la condición de ser mayor.'], error: .1,
    condition: 'La búsqueda exige que la cuarta sea al menos un 25 % mayor que el promedio del trío: aquí, 105 × 1,25 = 131,25. La tolerancia mide la desigualdad del trío; no elimina esta condición. Se admite la lectura inversa.',
  },
  artesanos_tres_iguales: {
    rule: 'Tomamos la cantidad mayor del trío, la dividimos por la menor y restamos 1. Así medimos la separación relativa sin exigir una cantidad fija.',
    example: '100, 105, 110',
    steps: ['La mayor es 110 y la menor es 100.', 'Error = (110 ÷ 100 − 1) × 100 = 10 %.', '100, 100, 100 daría 0 %: igualdad exacta.'], error: .1,
  },
  estatal_tres_pares: {
    rule: 'Calculamos la diferencia dentro de cada pareja, dividida por el promedio de sus dos cantidades. Conservamos el mayor de los tres errores: deben cumplir las tres parejas.',
    example: '100, 110 | 50, 50 | 70, 70',
    steps: ['Primera pareja: diferencia 10; promedio (100 + 110) ÷ 2 = 105.', 'Error = (10 ÷ 105) × 100 ≈ 9,52 %. Las otras parejas tienen 0 %.', 'El error del conjunto es el mayor: 9,52 %. No se promedian los tres errores.'], error: symmetricPairError,
    condition: 'Además, las tres parejas deben tener magnitudes distintas: las medias de dos parejas han de diferir al menos un 10 % según esta misma medida. Igualdad dentro de cada pareja y diferencia entre parejas son condiciones distintas.',
  },
  pareja_extremo: {
    rule: 'Comparamos las dos primeras cuerdas o las dos últimas. Dividimos su diferencia por el promedio de ambas cantidades y lo expresamos en porcentaje.',
    example: 'En el extremo: 100 y 110',
    steps: ['Diferencia: 110 − 100 = 10. Promedio: (100 + 110) ÷ 2 = 105.', 'Error = (10 ÷ 105) × 100 ≈ 9,52 %.', 'Si ambos extremos son evaluables, se conserva el de menor error. Una pareja interior no sirve para esta regla.'], error: symmetricPairError,
  },
};

export function CategoryErrorHelp({ pattern, tolerance }: { pattern: string; tolerance: number }) {
  const lesson = categoryErrorLessons[pattern];
  if (!lesson) return null;
  const threshold = [0, .1, .2][tolerance];
  const accepted = lesson.error <= threshold + 1e-12;
  return <details className="q1-error-help">
    <summary>¿Qué significa el error y cómo se calcula?</summary>
    <p>El error mide cuánto se aparta una relación de la forma que buscamos. <strong>0 % significa relación exacta.</strong> «Hasta 10 %» admite un error de esta medida menor o igual al 10 %.</p>
    <p>{lesson.rule}</p>
    <div className="q1-error-example"><span className="mono">EJEMPLO ILUSTRATIVO</span><strong>{lesson.example}</strong><ol>{lesson.steps.map(step => <li key={step}>{step}</li>)}</ol>
      <p className="q1-error-outcome" aria-live="polite"><strong>{format(lesson.error * 100)} % de error:</strong> {accepted ? 'este ejemplo entra' : 'este ejemplo queda fuera'} con {threshold === 0 ? 'la relación exacta' : `el margen de ${format(threshold * 100)} %`} seleccionado arriba.</p>
    </div>
    {lesson.condition && <p>{lesson.condition}</p>}
    <p>Probamos los tramos evaluables y conservamos el menor error por pieza. Si alguno cumple el margen elegido, contamos esa pieza una sola vez.</p>
    <p className="caption">Cada relación tiene su fórmula. Este porcentaje no es la probabilidad de que la coincidencia sea falsa ni la de haber identificado un oficio. Los controles estadísticos responden otra pregunta.</p>
  </details>;
}

type Row = Record<string, string>;
export function CategoryValidationHelp({ rows }: { rows?: Row[] }) {
  const row = rows?.find(r => r.family === 'artesanos_tres_iguales' && r.cohort === 'integras_conservadoras' && r.null === 'agrupacion' && Number(r.metric) === 0);
  const passing = rows?.filter(r => Number(r.p_holm_joint154_refined) <= .05).length;
  return <details className="method-note category-validation-help">
    <summary>¿Este parecido aparece más de lo esperable por azar?</summary>
    {row ? <>
      <h3>Una prueba concreta: tres cantidades iguales seguidas.</h3>
      <p>Este ejemplo evalúa los tríos exactos, con sus propios datos y controles. No cambia al seleccionar otra categoría arriba.</p>
      <ol className="category-test-steps">
        <li><strong>Contamos en los originales.</strong> De {format(Number(row.n_eligible))} fichas donde se podía buscar un trío, {format(Number(row.observed))} tenían al menos uno.</li>
        <li><strong>Redistribuimos las mismas cantidades.</strong> Conservamos los valores conocidos, sus posiciones desconocidas y la estructura de grupos de cada ficha, pero cambiamos qué valor ocupa cada cuerda.</li>
        <li><strong>Volvemos a buscar, {format(Number(row.b_refined))} veces.</strong> En cada mezcla repetimos la búsqueda. Así vemos cuántas coincidencias aparecen al reorganizar esas cantidades.</li>
      </ol>
      <ControlRange row={row}/>
      <Takeaway title="El original tiene más tríos que las mezclas.">Observamos {format(Number(row.observed))} fichas con la relación; las mezclas dan {format(Number(row.expected_refined), 1)} en promedio. El conteo original es aproximadamente {format(Number(row.observed) / Number(row.expected_refined), 1)} veces ese promedio. El respaldo se conserva tras corregir las múltiples comparaciones. Apoya una regularidad en este conjunto; no identifica oficios ni valida cada coincidencia del catálogo ampliado.</Takeaway>
      <details className="category-test-statistics"><summary>Cómo leer el resultado estadístico</summary>
        {row.at_floor_refined === 'True' && <p>Ninguna de las {format(Number(row.b_refined))} mezclas alcanzó el conteo original. El ajuste de Monte Carlo da p = 1 ÷ {format(Number(row.b_refined) + 1)} = {format(Number(row.p_raw_refined), 5)}. Es la resolución mínima de estas simulaciones; no permite precisar una p todavía menor.</p>}
        <p>Hicimos 154 comparaciones, así que corregimos por las oportunidades de encontrar una señal al probar muchas ideas. Con la corrección de Holm, esta prueba tiene <strong>p ajustada = {format(Number(row.p_holm_joint154_refined), 4)}</strong>, menor que el criterio de 0,05. Bajo este control conserva respaldo. Esa p no es una probabilidad de que una interpretación histórica sea correcta.</p>
        <p>En el balance completo, {passing} de {rows?.length} comparaciones conservan señal. Se reúnen en cuatro formas relacionadas, probadas con distintos márgenes, conjuntos de datos y controles: no son {passing} descubrimientos independientes.</p>
      </details>
    </> : <p role="status">La prueba auditada se mostrará cuando estén disponibles sus resultados.</p>}
  </details>;
}

import { useId } from 'react';

type Row = Record<string, string>;
const format = (value: number) => value.toLocaleString('es', { maximumFractionDigits: 1 });
const toleranceNames = ['Exacto', 'Hasta 5 %', 'Hasta 10 %', 'Hasta 20 %'];

/** Intervalo central de conteos nulos: no es un IC del efecto ni una regla de significación. */
export function ControlRange({ row, comparisons = 154, unit = 'registros', axisLabel = 'Cantidad de registros donde aparece la relación', caption }: { row: Row; comparisons?: number; unit?: string; axisLabel?: string; caption?: string }) {
  const id = useId();
  const lower = Number(row.lower_95), upper = Number(row.upper_95);
  const mean = Number(row.expected_refined), observed = Number(row.observed);
  const repetitions = Number(row.b_refined || 4999);
  if (![lower, upper, mean, observed].every(Number.isFinite)) return null;
  const max = Math.max(4, Math.ceil(Math.max(upper, observed, mean) / 4) * 4);
  const x = (value: number) => 45 + value / max * 550;
  const labelX = (value: number) => Math.min(505, Math.max(140, x(value)));
  return <figure className="stat-figure control-range">
    <h4>¿Hasta dónde llegaban las mezclas?</h4>
    <p>El promedio no cuenta toda la historia: al mezclar, unas veces aparecen más coincidencias y otras menos.</p>
    <div className="stat-chart-scroll"><svg className="control-range-svg" viewBox="0 0 640 230" role="img" aria-labelledby={`${id}-title ${id}-desc`}>
      <title id={`${id}-title`}>Comparación de los registros originales con la variación de las mezclas</title>
      <desc id={`${id}-desc`}>En las mezclas, el intervalo central del 95 % va de {format(lower)} a {format(upper)} {unit}, con promedio {format(mean)}. En los originales hay {observed}. El eje comienza en cero y usa la misma escala para ambas filas.</desc>
      <text x="45" y="25" className="chart-copy">En las mezclas: casi siempre entre {format(lower)} y {format(upper)}</text>
      <line x1="45" x2="595" y1="60" y2="60" className="chart-track"/>
      <rect x={x(lower)} y="49" width={Math.max(2, x(upper) - x(lower))} height="22" rx="3" className="chart-range"><title>{`Intervalo central del 95 %: ${format(lower)}–${format(upper)}`}</title></rect>
      <circle cx={x(mean)} cy="60" r="5" className="chart-control"><title>{`Promedio de las mezclas: ${format(mean)}`}</title></circle>
      <text x={labelX(mean)} y="91" textAnchor="middle" className="chart-small">Promedio: {format(mean)}</text>
      <line x1="45" x2="595" y1="140" y2="140" className="chart-track"/>
      <text x={labelX(observed)} y="121" textAnchor="middle" className="chart-copy chart-original-label">En los originales: {format(observed)}</text>
      <path d={`M ${x(observed)} 131 l 9 9 l -9 9 l -9 -9 Z`} className="chart-original"><title>{`${format(observed)} ${unit} originales con la relación`}</title></path>
      <line x1="45" x2="595" y1="185" y2="185" className="chart-axis"/>
      {[0,1,2,3,4].map(i => <g key={i}><line x1={x(max * i / 4)} x2={x(max * i / 4)} y1="185" y2="191" className="chart-axis"/><text x={x(max * i / 4)} y="211" textAnchor="middle" className="chart-small">{format(max * i / 4)}</text></g>)}
      <text x="320" y="229" textAnchor="middle" className="chart-small">{axisLabel}</text>
    </svg></div>
    <figcaption>{caption ?? <>La franja va del percentil 2,5 al 97,5 de los conteos de las {format(repetitions)} mezclas: delimita su zona central. Con conteos discretos puede contener más del 95 % de los controles. Es variación de los controles, no un margen de error de la cantidad original. Salir de la franja no basta para declarar una señal: también aplicamos la corrección por las {comparisons} comparaciones.</>}</figcaption>
  </figure>;
}

export function ToleranceChart({ rows, selected, onSelect }: { rows: Row[]; selected: number; onSelect: (value: number) => void }) {
  const ordered = [0,.05,.1,.2].map(t => rows.find(r => Number(r.metric) === t));
  if (ordered.some(r => !r)) return null;
  const max = Math.max(1, ...rows.flatMap(r => [Number(r.observed), Number(r.expected_refined)]));
  return <figure className="stat-figure tolerance-chart">
    <h4>¿Qué cambia si aceptamos un parecido menos exacto?</h4>
    <p>Podemos encontrar más coincidencias en los originales, pero también en las mezclas. Mira cómo cambian las dos cantidades.</p>
    <div className="stat-legend"><span><i className="original-key"/>Registros originales</span><span><i className="control-key"/>Promedio al mezclar</span></div>
    <div className="stat-chart-scroll"><div className="tolerance-columns" role="group" aria-label="Elegir cuánto parecido aceptamos; las cuatro columnas usan la misma escala">
      {ordered.map((r, i) => {
        const row = r!, observed = Number(row.observed), expected = Number(row.expected_refined);
        const supported = Number(row.p_holm_joint154_refined) <= .05;
        return <button className="tolerance-column" key={i} aria-pressed={selected === i} onClick={() => onSelect(i)}
          aria-label={`${toleranceNames[i]}: ${format(observed)} originales, ${format(expected)} de promedio al mezclar. ${supported ? 'Con señal corregida' : 'Sin señal corregida'}. Ver esta comparación.`}>
          <span className="tolerance-label">{toleranceNames[i]}</span>
          <span className="tolerance-bars" aria-hidden="true">
            <span className="tolerance-bar original-series" style={{ height: `${observed / max * 100}%` }}><b>{format(observed)}</b></span>
            <span className="tolerance-bar control-series" style={{ height: `${expected / max * 100}%` }}><b>{format(expected)}</b></span>
          </span>
          <span className="tolerance-zero" aria-hidden="true">0</span>
          <span className={`tolerance-outcome ${supported ? 'supported' : ''}`}>{supported ? 'Señal corregida' : 'Sin señal corregida'}</span>
        </button>;
      })}
    </div></div>
    <figcaption>Cada altura cuenta registros, desde cero y con una escala común. Toca una columna para ver su comparación completa abajo. «Señal corregida» indica que supera la corrección conjunta; las cuatro columnas prueban la misma relación con distinta exigencia.</figcaption>
  </figure>;
}

export function RelatedTests({ rows }: { rows: Row[] }) {
  const families = [
    { name: 'Tres cantidades iguales', keys: ['artesanos_tres_iguales'] },
    { name: 'Tres iguales y una mayor', keys: ['productores_tres_iguales_uno_mayor','productores_1_1_1_1_5'] },
    { name: 'Tres parejas contiguas', keys: ['tres_pares_estatales'] },
    { name: 'Pareja en un extremo', keys: ['reserva_pareada_terminal'] },
  ];
  const passing = rows.filter(r => Number(r.p_holm_joint154_refined) <= .05);
  return <figure className="stat-figure related-tests">
    <h4>¿Por qué 21 resultados no son 21 descubrimientos?</h4>
    <p>Cada cuadrado es una comparación que conservó una señal. Al reunirlas por lo que buscan, aparecen cuatro familias de formas.</p>
    <div className="related-test-rows">{families.map(f => {
      const count = passing.filter(r => f.keys.includes(r.family)).length;
      return <div className="related-test-row" key={f.name}><span>{f.name}</span><div className="related-test-dots" role="img" aria-label={`${count} comparaciones de esta familia conservan señal`}>{Array.from({ length: count }, (_, i) => <i key={i}/>)}</div><strong>{count}</strong></div>;
    })}</div>
    <p className="related-test-total"><strong>{passing.length} de {rows.length}</strong> comparaciones conservan señal; {rows.length - passing.length} no superan la corrección.</p>
    <figcaption>Una misma forma se probó con distintas tolerancias, conjuntos de registros y controles. Esas comparaciones comparten datos y no son confirmaciones independientes ni identificaciones de oficios.</figcaption>
  </figure>;
}

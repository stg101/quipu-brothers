import { useEffect, useState } from 'react';
import { fmt } from './components';
import { Choices, Sources } from './Story';
import { ShuffleAnimation } from './MiniQuipu';

export function ModelComparison() {
  const [pair, setPair] = useState(0);
  const values = [1000, 620, 500, 200, 10];
  return <details className="evidence-exploration"><summary>Ver una pareja del modelo junto a una pareja arqueológica</summary>
    <Choices items={values.map(v => `${fmt(v)} / ${fmt(v)}`)} value={pair} onChange={setPair} label="Parejas documentadas en QU0184"/>
    <div className="comparison-pieces">
      <div><span>Huánuco · construcción y sustento</span><div className="number-pair"><strong>400</strong><strong>400</strong></div><p>La lectura histórica asigna una actividad a cada cantidad.</p></div>
      <div><span>QU0184 · Pachacamac</span><div className="number-pair"><strong>{fmt(values[pair])}</strong><strong>{fmt(values[pair])}</strong></div><p>Dos cuerdas vecinas del mismo grupo registran cantidades iguales.</p></div>
    </div>
    <p>Coincide la relación «la misma cantidad en ambas cuerdas». El tamaño cambia; la actividad de QU0184 sigue sin identificar. Este ejemplo no valida por sí solo la pieza.</p>
    <p className="caption">Fragmentos numéricos documentados, sin reconstruir longitudes, colores ni distancias. Las cinco parejas de QU0184 están descritas en H-010.</p><Sources ids={['BOOTCAMP','H-010']}/>
  </details>;
}

export function ShuffleIllustration() {
  const [mode, setMode] = useState(0);
  const arrangements = [
    [[40,40,40,60], [20,null,20,30]],
    [[40,60,40,40], [30,null,20,20]],
    [[20,40,30,40], [40,null,60,20]],
  ];
  const notes = [
    'Partimos de dos grupos: el primero reúne un trío igual y una cantidad mayor.',
    'Las cantidades cambian de lugar dentro de cada grupo. Se conservan sus totales: 180 y 70 conocidos. El trío del primero ya no está junto.',
    'Las cantidades pueden cruzar de grupo: ahora sus totales conocidos son 130 y 120. Conservamos el conjunto de números y el hueco de información.',
  ];
  return <details className="evidence-exploration"><summary>Explorar qué cambia y qué se conserva en un control</summary>
    <Choices items={['Original ilustrativo','Mezclar dentro de cada grupo','Mezclar entre grupos']} value={mode} onChange={setMode} label="Ilustrar dos tipos de control"/>
    <div className="shuffle-groups" aria-live="polite">{arrangements[mode].map((group,i) => <div key={i}><span>Grupo {i+1}</span><div className="order-values">{group.map((v,j) => <span className={v === null ? 'unknown-value' : ''} key={j}>{v === null ? '?' : v}</span>)}</div><span>Total conocido: {group.reduce<number>((s,v) => s+(v ?? 0),0)}{group.includes(null) ? ' · falta una cantidad' : ''}</span></div>)}</div>
    <p aria-live="polite">{notes[mode]}</p><p className="caption">Ejemplo inventado para explicar los controles. «?» es un dato ausente, no cero; el total conocido es parcial. Estas tres disposiciones no son réplicas de las pruebas estadísticas.</p>
    <ShuffleAnimation mode={mode} onChange={setMode}/>
  </details>;
}

export function PairTolerance({ selected, onSelect }: { selected: number; onSelect: (value: number) => void }) {
  const limits = [0,5,10,20];
  const error = 2 * Math.abs(108-100) / (108+100) * 100;
  const accepted = error <= limits[selected];
  return <details className="evidence-exploration"><summary>Ver qué significa admitir una diferencia del {limits[selected]} %</summary>
    <Choices items={['Exacto','Hasta 5 %','Hasta 10 %','Hasta 20 %']} value={selected} onChange={onSelect} label="Cambiar la tolerancia del ejemplo y del gráfico"/>
    <div className="number-pair"><strong>100</strong><strong>108</strong></div>
    <p aria-live="polite"><strong>{accepted ? 'Esta pareja entra' : 'Esta pareja queda fuera'}</strong> con el criterio seleccionado. Su diferencia relativa es aproximadamente 7,7 %: no cumple el 5 %, pero sí el 10 %.</p>
    <p>La selección también actualiza los resultados del corpus en el gráfico de arriba. Admitir más diferencias puede aumentar tanto las coincidencias originales como las de control.</p>
    <p className="caption">Pareja ilustrativa, no arqueológica. Usamos la diferencia simétrica 2 × |100 − 108| / (100 + 108). Ilustra una pareja; la prueba de tres parejas exige además el resto de su estructura.</p>
  </details>;
}

export function CandidateStability({ rows, selected, onSelect }: { rows: Record<string,string>[]; selected: number; onSelect: (value: number) => void }) {
  return <details className="evidence-exploration"><summary>Comparar la estabilidad de las cinco piezas</summary><p>Volvimos a seleccionar candidatos con 18 configuraciones. Cada marca verde indica una presencia entre los cinco; las claras indican ausencias.</p>
    <div className="stability-list">{rows.map((r,i) => {
      const count = Number(r.top5_en_18_configs.split('/')[0]);
      return <button key={r.quipu_id} aria-pressed={selected === i} onClick={() => onSelect(i)} aria-label={`${r.quipu_id}: seleccionada en ${count} de 18 configuraciones. Ver esta pieza.`}>
        <span>{r.quipu_id}</span><span className="stability-marks" aria-hidden="true">{Array.from({length:18},(_,j) => <i key={j} className={j<count ? 'present' : ''}/>)}</span><strong>{count}/18</strong>
      </button>;
    })}</div><p className="caption">Marcas agrupadas por resultado; no representan el orden ni la identidad de las configuraciones. Estabilidad de selección no equivale a certeza histórica ni a significación individual. Toca una fila para actualizar la pieza que estás leyendo.</p>
  </details>;
}

type NetworkExample = { summary_only?: boolean; cord_count?: number; target: string; group: number; cord: number; values: number[]; total: number; value: number };
export function NetworkInspection({ target }: { target: string }) {
  const [rows, setRows] = useState<NetworkExample[]>([]);
  const [index, setIndex] = useState(0);
  const [error, setError] = useState('');
  useEffect(() => {
    const controller = new AbortController();
    fetch('/api/network-examples', {signal:controller.signal}).then(r => {
      if (!r.ok) throw Error('No se pudieron leer los ejemplos del corpus local.');
      return r.json();
    }).then(setRows).catch(e => {if(e.name !== 'AbortError') setError(e.message);});
    return () => controller.abort();
  }, []);
  const examples = rows.filter(r => r.target === target);
  const row = examples[index];
  return <details className="evidence-exploration"><summary>Abrir los números de una conexión</summary>
    {!row ? <p role="status">{error || 'Leyendo ejemplos documentados…'}</p> : <>
      <Choices items={examples.map(r => `Grupo ${r.group} · ${r.total === r.value ? 'igualdad exacta' : 'aproximación'}`)} value={index} onChange={setIndex} label="Inspeccionar una conexión numérica"/>
      <div className="network-numbers" aria-live="polite"><div><span>QU0502 · grupo {row.group}</span><p className="network-addition">{row.summary_only ? `Total de ${row.cord_count} cantidades` : row.values.map(fmt).join(' + ')}</p><strong>Suma: {fmt(row.total)}</strong></div><span className="network-equality">{row.total === row.value ? '=' : '≈'}</span><div><span>{target} · cuerda #{row.cord}</span><strong>{fmt(row.value)}</strong><p>{row.total === row.value ? 'Coincidencia exacta' : `Diferencia de ${fmt(Math.abs(row.total-row.value))}`}</p></div></div>
      <p className="caption">Correspondencias seleccionadas del recorrido detectado. En la presentación pública mostramos totales derivados, sin inventarios de cuerdas. La aproximación admite como máximo el mayor de 2 unidades o el 0,5 % de la suma, redondeado hacia arriba. Una correspondencia no demuestra por sí sola una transferencia histórica.</p>
    </>}
  </details>;
}

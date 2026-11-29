import { useEffect, useRef, useState, useSyncExternalStore } from 'react';
import { motion } from 'motion/react';
import { Pause, Play, RotateCcw, StepForward } from 'lucide-react';
import { CordStroke } from './components';

const motionQuery = '(prefers-reduced-motion: reduce)';
function subscribeMotionPreference(changed: () => void) {
  const query = window.matchMedia(motionQuery);
  query.addEventListener('change', changed);
  return () => query.removeEventListener('change', changed);
}
function motionPreference() { return window.matchMedia(motionQuery).matches; }
function useReducedMotionPreference() {
  return useSyncExternalStore(subscribeMotionPreference, motionPreference, () => false);
}

/** Esquemas de relaciones: sin escala física ni reconstrucción de nudos. */
export function ParentSumAnimation({ cord, total, values, selected, onSelect }: {
  cord: number; total: number; values: number[]; selected: number | null; onSelect: (index: number | null) => void;
}) {
  const reduced = useReducedMotionPreference();
  const [step, setStep] = useState(0);
  const [playing, setPlaying] = useState(false);
  const count = values.length;
  const done = step > count;
  const included = Math.min(step, count);
  const subtotal = values.slice(0, included).reduce((sum, value) => sum + value, 0);
  const active = done ? null : selected;
  const x = (index: number) => 150 + index * (350 / Math.max(1, count-1));

  function advance() {
    const next = step >= count+1 ? 1 : step+1;
    setStep(next);
    onSelect(next <= count ? next-1 : null);
    if (next > count) setPlaying(false);
  }
  useEffect(() => {
    if (selected !== null) setStep(selected+1);
  }, [selected]);
  useEffect(() => {
    if (!playing || reduced) return;
    const timer = window.setTimeout(advance, 1100);
    return () => window.clearTimeout(timer);
  }, [playing, step, reduced]);
  useEffect(() => { if (reduced) setPlaying(false); }, [reduced]);

  return <details className="evidence-exploration mini-sum" onToggle={event => { if (!event.currentTarget.open) setPlaying(false); }}>
    <summary>Recorrer la suma sobre un fragmento de cuerdas</summary>
    <p>Cada hija aporta una cantidad al detalle. Recorremos sus valores y comprobamos si el resultado coincide con el del padre.</p>
    <div className="mini-quipu">
      <svg viewBox="0 0 560 260" role="img" aria-label={`Esquema de la cuerda padre ${cord}, con valor ${total}, y sus ${count} hijas: ${values.join(', ')}. Suma recorrida: ${subtotal}.`}>
        <CordStroke d="M22 22H538" stroke="#aa9271"/>
        <CordStroke d="M78 22C78 63 76 98 130 104S390 100 514 104" stroke={done ? 'var(--accent)' : '#aa9271'}/>
        <text x="12" y="66" className="mini-parent-label">Padre</text>
        <text x="12" y="102" className={`mini-parent-value ${done ? 'mini-active-text' : ''}`}>{total}</text>
        {values.map((value,i) => <g key={i} className={active === i ? 'mini-selected-cord' : ''}>
          <CordStroke d={`M${x(i)} 104C${x(i)-3} 130 ${x(i)+4} 153 ${x(i)} 185`} stroke={active === i ? 'var(--accent)' : '#aa9271'}/>
          <ellipse cx={x(i)} cy="106" rx="4" ry="6" fill="none" stroke={active === i ? 'var(--accent)' : '#aa9271'} strokeWidth="2"/>
          <text x={x(i)} y="218" textAnchor="middle" className={active === i ? 'mini-active-text' : ''}>{value}</text>
          <text x={x(i)} y="243" textAnchor="middle" className="mini-cord-label">Hija {i+1}</text>
        </g>)}
        {!reduced && playing && active !== null && <motion.circle key={step} r="5" fill="var(--accent)" initial={{cx:x(active),cy:180,opacity:0}} animate={{cx:[x(active),x(active),90],cy:[180,104,80],opacity:[1,1,0]}} transition={{duration:.85,ease:'easeInOut'}}/>}
      </svg>
    </div>
    <div className="mini-controls" role="group" aria-label="Controlar el recorrido de la suma">
      {!reduced && <button onClick={() => {
        if (playing) {setPlaying(false);return;}
        if (step === 0 || done) {setStep(1);onSelect(0);}
        setPlaying(true);
      }}>{playing ? <Pause size={16}/> : <Play size={16}/>} {playing ? 'Pausar suma' : 'Reproducir suma'}</button>}
      <button onClick={() => {setPlaying(false);advance();}}><StepForward size={16}/>Siguiente paso</button>
      <button onClick={() => {setPlaying(false);setStep(0);onSelect(null);}}><RotateCcw size={16}/>Reiniciar suma</button>
    </div>
    <p className="mini-running-total" role="status">{step === 0 ? <>Por recorrer: <strong>{total}</strong> en el padre.</> : done ? <><strong>{subtotal} = {total}</strong> · El detalle coincide con el padre.</> : <><span>{values.slice(0,included).join(' + ')} = <strong>{subtotal}</strong></span> · Recorridas {included} de {count} hijas.</>}</p>
    <p className="caption">Valores documentados de QU0333. La forma, los anclajes y las longitudes son esquemáticos; no se representan sus nudos. El punto sigue nuestra lectura de la suma, no una secuencia histórica de construcción.{reduced ? ' Movimiento reducido: usa «Siguiente paso».' : ''}</p>
  </details>;
}

const tokens = [
  {id:'a',value:40}, {id:'b',value:40}, {id:'c',value:40}, {id:'d',value:60},
  {id:'e',value:20}, {id:'missing',value:null}, {id:'f',value:20}, {id:'g',value:30},
];
const layouts = [
  ['a','b','c','d','e','missing','f','g'],
  ['a','d','b','c','g','missing','e','f'],
  ['e','a','g','b','c','missing','d','f'],
];

export function ShuffleAnimation({ mode, onChange }: { mode: number; onChange: (mode: number) => void }) {
  const reduced = useReducedMotionPreference();
  const [playing, setPlaying] = useState(false);
  const [compact, setCompact] = useState(false);
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const observer = new ResizeObserver(([entry]) => {
      if (entry.contentRect.width > 0) setCompact(entry.contentRect.width < 450);
    });
    if (ref.current) observer.observe(ref.current);
    return () => observer.disconnect();
  }, []);
  useEffect(() => {
    if (!playing || reduced) return;
    const timer = window.setTimeout(() => {
      if (mode < 2) onChange(mode+1);
      else setPlaying(false);
    }, 1600);
    return () => window.clearTimeout(timer);
  }, [playing, mode, reduced, onChange]);
  useEffect(() => {if (reduced) setPlaying(false);}, [reduced]);
  const x = (position: number) => compact ? 40+(position%4)*80 : 42+position*65+(position>=4 ? 20 : 0);
  const y = (position: number) => compact && position>=4 ? 190 : 0;

  return <details className="evidence-exploration mini-shuffle" onToggle={event => {if (!event.currentTarget.open) setPlaying(false);}}>
    <summary>Ver cómo se mueven las cantidades sobre las cuerdas</summary>
    <div className="mini-quipu" ref={ref}>
      <svg viewBox={compact ? '0 0 320 390' : '0 0 560 205'} role="img" aria-label={`Control ilustrativo: ${['original','mezcla dentro de cada grupo','mezcla entre grupos'][mode]}. Las mismas cantidades se redistribuyen; el valor ausente permanece en la segunda posición del grupo 2.`}>
        {[0,1].map(group => <g key={group}>
          <text x={compact ? 160 : group ? 440 : 140} y={compact && group ? 211 : 21} textAnchor="middle" className="mini-group-label">Grupo {group+1}</text>
          <CordStroke d={compact ? `M18 ${45+group*190}H302` : group ? 'M316 45H538' : 'M20 45H260'} stroke="#aa9271"/>
        </g>)}
        {tokens.map(token => {
          const position = layouts[mode].indexOf(token.id);
          return <motion.g key={token.id} data-cord-token={token.id} initial={false} animate={{x:x(position),y:y(position)}} transition={{duration:reduced || token.value === null ? 0 : .8,ease:'easeInOut'}}>
            <CordStroke d="M0 45C-3 70 4 94 0 123" stroke={token.value === null ? '#8f9683' : 'var(--accent)'} missing={token.value === null}/>
            <ellipse cx="0" cy="47" rx="4" ry="6" fill="none" stroke="#aa9271" strokeWidth="2"/>
            <text x="0" y="155" textAnchor="middle" className={token.value === null ? 'mini-unknown' : ''}>{token.value ?? '?'}</text>
            {token.value === null && <text x="0" y="180" textAnchor="middle" className="mini-cord-label">Ausente</text>}
          </motion.g>;
        })}
      </svg>
    </div>
    <div className="mini-controls" role="group" aria-label="Controlar la mezcla ilustrativa">
      {!reduced && <button onClick={() => {
        if (playing) setPlaying(false);
        else {onChange(0);setPlaying(true);}
      }}>{playing ? <Pause size={16}/> : <Play size={16}/>} {playing ? 'Pausar mezcla' : 'Reproducir mezcla'}</button>}
      <button onClick={() => {setPlaying(false);onChange((mode+1)%3);}}><StepForward size={16}/>Siguiente disposición</button>
      <button onClick={() => {setPlaying(false);onChange(0);}}><RotateCcw size={16}/>Volver al original</button>
    </div>
    <p role="status">{['Original: las cantidades aún no se han mezclado.','Mezcla dentro de cada grupo: ninguna cantidad cruza al otro.','Mezcla entre grupos: las cantidades pueden cruzar; el hueco sigue fijo.'][mode]}</p>
    <p className="caption">Mismas cantidades que el ejemplo de arriba, inventadas para explicar el control. Se mueve el valor entre posiciones de cuerdas; no se simula un traslado físico del objeto ni una corrida estadística. Longitudes y anclajes ilustrativos.{reduced ? ' Movimiento reducido: usa «Siguiente disposición».' : ''}</p>
  </details>;
}

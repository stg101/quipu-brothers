import { createContext, useContext } from 'react';
import { motion, useReducedMotion } from 'motion/react';
import { ArrowUpRight, Lightbulb } from 'lucide-react';
import { fmt } from './components';

export const SourceContext = createContext<(id: string) => void>(() => {});
export const sourceNames: Record<string, string> = { BOOTCAMP: 'La lectura histórica de Huánuco', SIMILARES: 'Clusters y vecinos', REPARTOS: 'Bloques y repartos', PARCIALES: 'Evidencia parcial', COBERTURA: 'Cobertura del modelo', SEPARADORES: 'Huecos y cierre', BASES: 'Bases de la hackatón', README: 'Proyecto y declaración de IA', GUIA: 'Convenciones de trabajo', REGISTRO: 'Registro de hallazgos', PLANTILLA: 'Plantilla de hallazgo', METODOLOGIA: 'Método de desarrollo' };
export function Sources({ ids }: { ids: string[] | readonly string[] }) {
  const open = useContext(SourceContext);
  return <div className="source-links"><span>Fuentes y evidencia</span>{ids.map(id => <button key={id} onClick={() => open(id)}>{sourceNames[id] || id}<ArrowUpRight size={14}/></button>)}</div>;
}
export function StorySection({ chapter, index, title, question, children, source }: {
  chapter: string; index: number; title: string; question: string; children: React.ReactNode; source: string[];
}) {
  return <section className="story-section" id={`${chapter}--${index}`} aria-labelledby={`${chapter}-heading-${index}`}>
    <div className="story-heading"><span className="story-marker mono">{String(index+1).padStart(2, '0')}</span><div><h2 id={`${chapter}-heading-${index}`}>{title}</h2><p>{question}</p></div></div>
    <div className="story-body">{children}</div><Sources ids={source}/>
  </section>;
}
export function Takeaway({ title, children, kind = 'insight' }: { title: string; children: React.ReactNode; kind?: 'insight' | 'limit' }) {
  return <div className={`takeaway ${kind}`}><Lightbulb size={21} strokeWidth={1.5}/><div><h3>{title}</h3><p>{children}</p></div></div>;
}
export function Choices({ items, value, onChange, label }: { items: string[]; value: number; onChange: (n: number) => void; label: string }) {
  return <div className="choices" role="group" aria-label={label}>{items.map((item, i) => <button key={item} aria-pressed={value === i} onClick={() => onChange(i)}>{item}</button>)}</div>;
}
export function Bars({ rows, unit, max }: { rows: { label: string; value: number; accent?: boolean; note?: string }[]; unit: string; max?: number }) {
  const reduced = useReducedMotion();
  const limit = max || Math.max(...rows.map(row => row.value), 1);
  return <div className="data-bars" role="group" aria-label={unit}><div className="chart-label">{unit}</div>{rows.map(row => <div className="data-bar-row" key={row.label}><div className="bar-label"><span>{row.label}</span><strong>{fmt(row.value)}</strong></div><div className="bar-track"><motion.div initial={false} animate={{ width: `${row.value/limit*100}%` }} transition={{ duration: reduced ? 0 : .45 }} className={row.accent ? 'accent-fill' : ''}/></div>{row.note && <span className="chart-note">{row.note}</span>}</div>)}</div>;
}
export function Stat({ value, label, note }: { value: string; label: string; note?: string }) {
  return <div className="big-stat"><strong>{value}</strong><span>{label}</span>{note && <p>{note}</p>}</div>;
}
export function Unavailable({ error }: { error: string }) {
  return <div className="unavailable" role="status"><h3>{error ? 'No pudimos leer los registros.' : 'Leyendo la evidencia local…'}</h3><p>{error || 'La exploración conserva los datos oficiales fuera del código de la app.'}</p>{error && <button className="secondary" onClick={() => location.reload()}>Volver a intentar</button>}</div>;
}

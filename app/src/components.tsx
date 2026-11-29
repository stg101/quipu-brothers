import { useEffect, useRef } from 'react';
import { motion, useReducedMotion } from 'motion/react';
import { X } from 'lucide-react';

export type Cord = { id: string; order: number; value: number | null; color: string | null; status: string };
export type Group = { key: string; cord_count?: number; cords: Cord[]; total: number; known: number; missing: number };
export type Candidate = { quipu_id: string; alias: string | null; provenance: string | null; museum: string | null; record: number; groups: Group[]; reversed: boolean; coverage: number; score: number };
export type Research = { summary_only?: boolean; reference: Group[]; matches: Candidate[]; count: number; reference_cords: number };
export type View = 'cords' | 'values';
const nf = new Intl.NumberFormat('es-PE');
export const fmt = (n: number) => nf.format(n);
function cordColors(code: string | null): [string, string] {
  const palette: Record<string, string> = { W: '#d8cfb9', AB: '#9b7856', KB: '#625747', MB: '#8b6750', LB: '#b99673', DB: '#66503e', GG: '#a9aa8c', BL: '#748f9a', B: '#70635b', R: '#a26e54', R0: '#a26e54', Y: '#c2a46b' };
  const parts = (code || '').split(/[:|\-]/).map(s => s.trim());
  return [palette[parts[0]] || '#aa9074', palette[parts[1]] || palette[parts[0]] || '#aa9074'];
}

export function KnotLogo() {
  return <svg viewBox="0 0 42 46" fill="none" aria-hidden="true"><path d="M5 8C15 4 27 13 37 8M10 8v26m11-25v32M32 9v25" stroke="currentColor" strokeWidth="3" strokeLinecap="round"/><path d="m7 23 6 2m-6 2 6 2m5-9 6 2m-6 2 6 2m-6 2 6 2m5-7 6 2m-6 2 6 2" stroke="currentColor" strokeWidth="3.5" strokeLinecap="round"/></svg>;
}

export function CordStroke({ d, stroke, missing = false }: { d: string; stroke: string; missing?: boolean }) {
  return <g>
    <path d={d} stroke="#564c3c" strokeOpacity=".1" strokeWidth="5" fill="none" transform="translate(1 1)"/>
    <path d={d} stroke={stroke} strokeWidth="3.7" strokeLinecap="round" fill="none" strokeDasharray={missing ? '3 5' : undefined}/>
    <path d={d} stroke="#fff" strokeOpacity=".28" strokeWidth="1" fill="none" strokeDasharray="2 4"/>
  </g>;
}

function CordBundle({ group, selected, prefix }: { group: Group; selected: boolean; prefix: string }) {
  const count = group.cords.length;
  const span = Math.min(80, Math.max(14, count * 12));
  return <svg className="bundle" viewBox="0 0 112 164" aria-hidden="true">
    <defs>{group.cords.map((cord, i) => {
      const colors = cordColors(cord.color);
      return <linearGradient id={`${prefix}-${i}`} key={cord.id} x1="0" x2="1"><stop stopColor={colors[0]}/><stop offset=".43" stopColor={colors[1]}/><stop offset=".64" stopColor={colors[0]}/><stop offset="1" stopColor={colors[1]}/></linearGradient>;
    })}</defs>
    {group.cords.map((cord, i) => {
      const x = count === 1 ? 56 : 56 - span/2 + span*i/(count-1);
      const end = 101 + (i*13 + cord.order*7) % 29;
      const d = `M${x} 15 C${x-2} 35 ${x+3} 58 ${x} 76 S${x-3} ${end-13} ${x+1} ${end}`;
      return <g key={cord.id} opacity={cord.value === null ? .5 : 1}>
        <CordStroke d={d} stroke={`url(#${prefix}-${i})`} missing={cord.value === null}/>
        <ellipse cx={x} cy="17" rx="3.4" ry="5" stroke={cordColors(cord.color)[0]} strokeWidth="2" fill="none"/>
        {selected && <circle cx={x+1} cy={end+7} r="2" fill="var(--accent)"/>}
      </g>;
    })}
  </svg>;
}

export function GroupDrawing({ groups, view, selected, onSelect, id, scale }: {
  groups: Group[]; view: View; selected: number | null; onSelect: (index: number) => void; id: string; scale: number;
}) {
  const reduceMotion = useReducedMotion();
  if (groups.some(g => g.cord_count !== undefined)) view = 'values';
  const total = groups.reduce((sum, g) => sum+g.total, 0);
  return <div className={`group-drawing ${view === 'cords' ? 'with-rope' : 'with-bars'}`}>
    {view === 'cords' && <div className="primary-cord" aria-hidden="true"/>}
    {groups.map((group, i) => <motion.button layout key={`${id}-${group.key}`} className={`group ${selected === i ? 'selected' : ''}`} onClick={() => onSelect(i)} aria-pressed={selected === i} aria-label={`Posición ${i+1}: ${fmt(group.total)} en ${group.cord_count ?? group.cords.length} cuerdas; ${group.missing} valores sin registrar`} transition={{ type: 'spring', stiffness: 130, damping: 22 }}>
      <span className="group-number mono">{i+1}</span>
      <div className="group-shape">
        {view === 'cords' ? <CordBundle group={group} selected={selected === i} prefix={`${id}-${group.key}`}/> : <div className="bar-area"><motion.div className="quantity-bar" initial={reduceMotion ? false : { height: 0 }} animate={{ height: `${group.total / total / scale * 85}%` }} transition={reduceMotion ? { duration: 0 } : { type: 'spring', stiffness: 120, damping: 22 }}/><span className="bar-percent">{(group.total / total * 100).toFixed(1)} %</span></div>}
      </div>
      <span className="group-total">{fmt(group.total)}{group.missing > 0 && <sup>*</sup>}</span>
      <span className="group-count">{group.cord_count ?? group.cords.length} {(group.cord_count ?? group.cords.length) === 1 ? 'cuerda' : 'cuerdas'}</span>
    </motion.button>)}
  </div>;
}

export function Modal({ open, close, children, label }: { open: boolean; close: () => void; children: React.ReactNode; label: string }) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const dialog = ref.current!;
    if (open && !dialog.open) dialog.showModal();
    else if (!open && dialog.open) dialog.close();
  }, [open]);
  return <dialog ref={ref} className="modal" aria-label={label} onCancel={close} onClick={e => { if (e.target === ref.current) close(); }}><div className="modal-content"><button className="close-button" onClick={close} aria-label="Cerrar"><X size={20}/></button>{children}</div></dialog>;
}

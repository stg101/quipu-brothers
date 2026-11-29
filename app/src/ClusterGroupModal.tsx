import { useMemo, useRef, useState } from 'react';
import { ArrowRight, Search } from 'lucide-react';
import { Modal } from './components';
import type { AtlasPoint } from './ResearchAtlas';

type Row = Record<string, string>;
const format = (value: number, digits = 1) => value.toLocaleString('es', { maximumFractionDigits: digits });
const percent = (value: number | null | undefined) => value == null ? 'Sin dato' : `${format(value * 100)} %`;
const traits = [
  { key:'mult10_fraction', label:'Cantidades múltiplos de diez' },
  { key:'adjacent_pair_fraction', label:'Pares vecinos semejantes' },
  { key:'color_switch_fraction', label:'Cambios de color' },
  { key:'compound_color_fraction', label:'Colores compuestos' },
];
function medianValue(profile: Row, key: string) {
  return profile[key] == null || profile[key] === '' ? null : Number(profile[key]);
}

/** Silueta basada solo en el conteo agregado: no exporta inventarios del corpus. */
function QuipuSilhouette({ point }: { point: AtlasPoint }) {
  const path = useMemo(() => Array.from({length: point.n_L1}, (_,i) => {
    const x=25+(i+.5)*590/point.n_L1;
    return `M${x} 20q-2 32 0 55t0 45`;
  }).join(' '), [point.n_L1]);
  return <figure className="cluster-quipu"><svg viewBox="0 0 640 160" role="img" aria-label={`Silueta esquemática de ${point.q}, basada en el conteo de ${point.n_L1} cuerdas principales. No reconstruye el objeto.`}><path d="M16 20H624" fill="none" stroke="#9c876b" strokeWidth="4" strokeLinecap="round"/><path d={path} fill="none" stroke="#879477" strokeWidth={point.n_L1>250?.5:1} opacity=".8"/></svg><figcaption>{point.n_L1} cuerdas principales registradas. Silueta basada solo en ese conteo: no reproduce orden, longitudes, colores ni nudos originales.</figcaption></figure>;
}

export function ClusterGroupContent({ profile, points, onLocate }: { profile: Row; points: AtlasPoint[]; onLocate: (q: string) => void }) {
  const members=points.filter(p=>p.cluster===Number(profile.cluster)).sort((a,b)=>a.q.localeCompare(b.q));
  const [selected,setSelected]=useState(profile.medoid), [query,setQuery]=useState('');
  const heading=useRef<HTMLHeadingElement>(null);
  function selectMember(q:string) {
    setSelected(q);setQuery('');
    requestAnimationFrame(()=>{heading.current?.focus({preventScroll:true});heading.current?.closest('dialog')?.scrollTo({top:0,behavior:window.matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});});
  }
  const point=members.find(p=>p.q===selected)||members[0];
  const listed=members.filter(p=>`${p.q} ${p.site} ${p.catalog}`.toLowerCase().includes(query.toLowerCase()));
  if(!point)return <p role="status">No hay miembros disponibles para este grupo.</p>;
  const moreRound=Number(profile.mult10_fraction)>=.5;
  const known=Object.keys(point.features).length;
  return <div className="cluster-group-content">
    <span className="eyebrow mono">GRUPO {profile.cluster} · {members.length} PIEZAS</span>
    <h2 ref={heading} tabIndex={-1}>{point.q}{point.q===profile.medoid?' · ejemplar central':''}</h2>
    <p>{point.site==='sin_registro'?'Procedencia no registrada':point.site} · serie {point.catalog} · {point.known} de {known} rasgos conocidos.</p>
    <QuipuSilhouette point={point}/>
    <div className="cluster-group-explanation"><h3>{moreRound?'Un grupo con más cantidades redondas y pares semejantes.':'Un grupo con menos cantidades redondas y pares semejantes.'}</h3><p>Estos dos indicadores resumen una diferencia visible entre grupos. La selección usa todas las familias de rasgos; no identifica por sí sola un género estatal o local.</p><p><strong>Central no significa idéntico al promedio.</strong> {profile.medoid} se eligió por sus distancias a las otras piezas sobre los rasgos compartidos. Puede tener datos ausentes y no cumplir cada patrón que predomina en el grupo.</p></div>
    <h3>La pieza frente al perfil de su grupo</h3>
    <div className="cluster-profile-key"><span><i/>{point.q}</span><span><i/>Mediana del grupo</span></div>
    <div className="cluster-profile-rows">{traits.map(({key,label})=>{
      const value=point.features[key], median=medianValue(profile,key);
      return <div key={key}><strong>{label}</strong><div className="cluster-profile-series"><span>{point.q}</span><div>{value!=null&&<i style={{width:`${value*100}%`}}/>}</div><b>{percent(value)}</b></div><div className="cluster-profile-series group-series"><span>Grupo</span><div>{median!=null&&<i style={{width:`${median*100}%`}}/>}</div><b>{percent(median)}</b></div></div>;
    })}</div>
    <p className="caption">Cada porcentaje usa los datos evaluables de esa característica. La mediana resume las piezas del grupo que tienen ese dato: no es un porcentaje de pertenencia. «Sin dato» no equivale a cero.</p>
    {point.q==='QU0168'&&<div className="cluster-local-example"><h3>Una cuenta localizada de QU0168</h3><div><span>Cuerdas 1–4<strong>1 000</strong></span><span aria-hidden="true">+</span><span>Cuerdas 5–8<strong>1 000</strong></span></div><p>Dos bloques suman lo mismo. El reparto resiste mezclar cantidades, pero no mover grupos completos. Es otra pista de esta pieza; no explica por sí sola su pertenencia al grupo ni confirma una división estatal/local.</p></div>}
    <button className="secondary cluster-locate" onClick={()=>onLocate(point.q)}>Localizar {point.q} en el mapa<ArrowRight size={16}/></button>
    <section className="cluster-members"><h3>Todos los miembros del grupo</h3><label className="atlas-search"><Search size={16}/><input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Código, procedencia o serie" aria-label="Buscar entre los miembros del grupo"/></label><p className="caption">{listed.length} de {members.length} piezas. Abre una ficha para compararla con el mismo grupo.</p><div className="cluster-members-scroll"><table className="evidence-table"><thead><tr><th>Pieza</th><th>Procedencia</th><th>Múltiplos de 10</th><th>Pares semejantes</th><th>Rasgos conocidos</th></tr></thead><tbody>{listed.map(member=><tr key={member.q} className={member.q===point.q?'current-member':''}><th scope="row"><button aria-pressed={member.q===point.q} onClick={()=>selectMember(member.q)}>{member.q}{member.q===profile.medoid&&<small>Central</small>}<span>Ver ficha<ArrowRight size={12}/></span></button></th><td>{member.site==='sin_registro'?'Sin registro':member.site}</td><td>{percent(member.features.mult10_fraction)}</td><td>{percent(member.features.adjacent_pair_fraction)}</td><td>{member.known} / {Object.keys(member.features).length}</td></tr>)}</tbody></table>{!listed.length&&<p>No hay miembros que coincidan con esa búsqueda.</p>}</div></section>
    <p className="caption">La tabla corresponde a esta vista del clustering. Cambiar los rasgos puede cambiar los grupos y su ejemplar central. Los datos mostrados son indicadores derivados, no inventarios originales de cuerdas.</p>
  </div>;
}

export default function ClusterGroupModal({ profile, points, close, onLocate }: { profile: Row | null; points: AtlasPoint[]; close: () => void; onLocate: (q: string) => void }) {
  return <Modal open={profile!==null} close={close} label="Ejemplar central y miembros del grupo">{profile&&<ClusterGroupContent key={`${profile.view}-${profile.cluster}`} profile={profile} points={points} onLocate={onLocate}/>}</Modal>;
}

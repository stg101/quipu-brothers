import { useMemo, useState } from 'react';
import { ArrowLeft, ArrowRight, Search } from 'lucide-react';
import { Modal } from './components';
import { Choices, Sources, Unavailable } from './Story';
import type { JourneyData } from './journey';
import type { AtlasEvidence } from './ResearchAtlas';
import { ethnoContexts } from './ethnoSources';
import { currentEthnoHypotheses, type EthnoStatus } from './ethnoHypotheses';
import './ethno-hypotheses.css';
const statuses:Record<EthnoStatus,string>={supported:'Con respaldo acotado',limited:'Condicionado',unsupported:'Sin respaldo en esta prueba',open:'Abierto / no identificado'};
const priority=['N1','N2','N3','N4','N5','N6','N7','N8','N9','N10','N11','N12','M1','M2','M3','M4','M5','M6','M8','P1','P2','P3','P4','P5','A1'];
const testimony=(value:string)=>value==='Directo'?'Testimonio relacionado':value==='Análogo'?'Analogía histórica':value==='Modelo'?'Reconstrucción moderna':'Sin testimonio identificado';

export default function EthnoHypotheses({journey,data}:{journey:JourneyData|null;data:AtlasEvidence|null}) {
  const [scope,setScope]=useState(0),[status,setStatus]=useState('all'),[search,setSearch]=useState(''),[page,setPage]=useState(0),[selected,setSelected]=useState<string|null>(null);
  const rows=useMemo(()=>journey&&data?currentEthnoHypotheses(journey,data):null,[journey,data]);
  if(!rows)return <Unavailable error="Preparando el balance de hipótesis con la evidencia actual…"/>;
  const filtered=rows.filter(r=>(scope===1||priority.includes(r.id))&&(status==='all'||r.status===status)&&`${r.title} ${r.simple} ${r.family} ${r.result}`.toLowerCase().includes(search.toLowerCase())).sort((a,b)=>{
    if(scope===1)return 0;
    return priority.indexOf(a.id)-priority.indexOf(b.id);
  });
  const lastPage=Math.max(0,Math.ceil(filtered.length/8)-1),activePage=Math.min(page,lastPage),visible=filtered.slice(activePage*8,activePage*8+8);
  const chosen=rows.find(r=>r.id===selected),context=chosen?ethnoContexts[chosen.context]:null;
  return <div className="exhibit ethno-hypotheses">
    <div className="ethno-reading-key"><strong>Cómo leerla</strong><p>Una fuente histórica inspira o contextualiza una hipótesis. El respaldo de la prueba se evalúa aparte: un parecido numérico no identifica automáticamente el mismo oficio.</p></div>
    <Choices items={['Huánuco y las búsquedas actuales · 25','Todo el catálogo · 60']} value={scope} onChange={v=>{setScope(v);setPage(0);}} label="Alcance de las hipótesis etnohistóricas"/>
    <div className="ethno-table-controls"><label className="atlas-search"><Search size={16}/><input value={search} onChange={e=>{setSearch(e.target.value);setPage(0);}} placeholder="Buscar una hipótesis" aria-label="Buscar una hipótesis etnohistórica"/></label><label>Balance<select value={status} onChange={e=>{setStatus(e.target.value);setPage(0);}}><option value="all">Todos</option>{Object.entries(statuses).map(([key,label])=><option key={key} value={key}>{label}</option>)}</select></label></div>
    <p className="caption">{filtered.length} hipótesis en esta vista. Balance actualizado con los hallazgos vigentes; las filas conservan sus propios datos y controles. No son descubrimientos independientes.</p>
    <div className="atlas-scroll"><table className="evidence-table ethno-table"><caption>De la pista histórica a lo que pudimos comprobar</caption><thead><tr><th>Hipótesis</th><th>Pista etnohistórica</th><th>Balance actual</th><th>Detalle</th></tr></thead><tbody>{visible.map(r=><tr key={r.id}><th scope="row">{r.title}</th><td><span className="ethno-origin">{testimony(r.testimony)}</span><small>{ethnoContexts[r.context]?.title}</small></td><td><span className={`ethno-status ${r.status}`}>{statuses[r.status]}</span><p>{r.result}</p></td><td><button className="ethno-open" aria-haspopup="dialog" onClick={()=>setSelected(r.id)}>Ver fuente y prueba<ArrowRight size={14}/></button></td></tr>)}</tbody></table>{!visible.length&&<p>No hay hipótesis con esos filtros.</p>}</div>
    <nav className="ethno-pagination" aria-label="Páginas de la tabla de hipótesis"><button className="secondary" onClick={()=>setPage(activePage-1)} disabled={activePage===0}><ArrowLeft size={14}/>Anterior</button><span>Página {activePage+1} de {lastPage+1}</span><button className="secondary" onClick={()=>setPage(activePage+1)} disabled={activePage===lastPage}>Siguiente<ArrowRight size={14}/></button></nav>
    <details className="ethno-table-notes"><summary>Qué se actualizó respecto de la tabla de la presentación</summary><p>El perfil ordinal corregido conserva señal agregada, aunque no identifica seis oficios. Una pareja exacta no tiene el mismo resultado que una aproximada al 10 %. Los grupos nuevos tienen controles distintos del primer clustering. Los repartos de QU0168 y QU0120 mantienen su propio grado de respaldo.</p><p>La tabla no reutiliza los semáforos globales ni los recálculos de la presentación independiente. Cada dictamen remite a la evidencia del proyecto que se puede abrir en su detalle; las pruebas no integradas quedan señaladas como abiertas.</p></details>
    <Modal open={!!chosen} close={()=>setSelected(null)} label="Hipótesis, fuente histórica y evidencia actual">{chosen&&context&&<><span className="eyebrow mono">HIPÓTESIS {chosen.id} · {chosen.family}</span><h2>{chosen.title}</h2><span className={`ethno-status ${chosen.status}`}>{statuses[chosen.status]}</span><div className="ethno-detail"><section><h3>La pista etnohistórica</h3><p><strong>{context.title}</strong>{context.when&&` · ${context.when}`}</p><p>{chosen.historicalClaim}</p><p className="caption">Fuente citada en la presentación: {chosen.citation||context.citation}</p><p><strong>Su límite:</strong> {context.limit}</p></section><section><h3>La prueba y su resultado vigente</h3><p>{chosen.evidence}</p><p><strong>{chosen.result}.</strong> {chosen.limit}</p><Sources ids={chosen.sources}/></section></div></>}</Modal>
  </div>;
}

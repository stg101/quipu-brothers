import { Check, CircleHelp } from 'lucide-react';
import type { AtlasEvidence } from './ResearchAtlas';
import type { JourneyData } from './journey';
import { validationRows } from './validation';
export type SlideEvidence=AtlasEvidence & {execution:AtlasEvidence['execution']&{n_vectors:number;n_representatives:number;n_cluster:number}};
const format=(v:number|string,d=1)=>Number(v).toLocaleString('es',{maximumFractionDigits:d});
const candidates=['QU0552','QU0184','QU0242','QU0051','QU0032'];

function CordMotif({values}:{values:number[]}){
 const w=values.length*100;
 return <svg className="pitch-cords" viewBox={`0 0 ${w} 150`} role="img" aria-label={`Cantidades ${values.join(', ')}`}><line x1="10" x2={w-10} y1="18" y2="18" stroke="#a48b6b" strokeWidth="3"/>{values.map((v,i)=><g key={i}><path d={`M${50+i*100} 18 Q${46+i*100} 47 ${50+i*100} 80`} stroke="#a48b6b" strokeWidth="3" fill="none"/><text x={50+i*100} y="119" textAnchor="middle">{v}</text></g>)}</svg>;
}
export function ModelSlide(){
 return <><div className="pitch-motifs">{[{label:'Parejas iguales',values:[400,400],ratio:'1 : 1'},{label:'Tríos iguales',values:[40,40,40],ratio:'1 : 1 : 1'},{label:'Una proporción',values:[400,40],ratio:'10 : 1'}].map(r=><div key={r.label}><span className="pitch-label">{r.label}</span><CordMotif values={r.values}/><strong>{r.ratio}</strong></div>)}</div><p className="pitch-insight">Cambiar la escala puede conservar la relación.</p><p className="pitch-caption">Cantidades del modelo. Dibujos esquemáticos: no representan longitudes ni reconstruyen nudos.</p></>;
}
export function RelationsSlide({data}:{data:SlideEvidence}){
 const defs=[['artesanos_tres_iguales','Tres cantidades iguales'],['tejedores_10_1','Relación diez a uno'],['estatal_tres_pares','Tres parejas de magnitudes distintas']];
 return <><div className="pitch-relation-rows">{defs.map(([key,label])=>{const r=data.categories.find(r=>r.pattern===key)!;return <div key={key}><div><h3>{label}</h3><span>Relación exacta · {r.evaluable_q} piezas evaluables</span></div><div className="pitch-relation-meter"><span style={{width:`${Number(r.exact)/Number(r.evaluable_q)*100}%`}}/></div><strong>{r.exact}<small>piezas</small></strong></div>;})}</div><div className="pitch-inline-summary"><span><strong>{data.execution.n_vectors}</strong> fichas con perfiles parciales</span><span>Cantidades, estructura y color</span></div><p className="pitch-caption">Búsqueda descriptiva, resumida por pieza. Denominadores distintos; las listas pueden solaparse. No identifica oficios.</p></>;
}
export function RepartitionsSlide({data}:{data:SlideEvidence}){
 return <><div className="pitch-repartitions">{['QU0168','QU0120'].map(q=>{const r=data.blocks.find(r=>r.q===q)!;return <div key={q}><div className="pitch-case-name"><h3>{q}</h3><span>{q==='QU0168'?'Respaldo condicionado al control':'Candidato descriptivo'}</span></div><div className="pitch-sums">{[r.left,r.right].map((v,i)=><div key={i}><span>Bloque {i?'B':'A'}</span><strong>{format(v,0)}</strong><div><span style={{width:`${Number(v)/Math.max(Number(r.left),Number(r.right))*100}%`}}/></div></div>)}</div><p>{q==='QU0168'?'8 de 8 cantidades encajan en pasos de 1 % de 1 000.':'29 de 31 cantidades caen exactamente en pasos de 0,25 % de una referencia de 4 000.'}</p></div>;})}</div><p className="pitch-insight">Repartos localizados; la función estatal/local sigue abierta.</p></>;
}
export function MapSlide({data}:{data:SlideEvidence}){
 const atlas=data.atlas.views.con_construccion,points=atlas.points,ref=atlas.references[0];
 const x0=Math.min(...points.map(p=>p.x)),x1=Math.max(...points.map(p=>p.x)),y0=Math.min(...points.map(p=>p.y)),y1=Math.max(...points.map(p=>p.y));
 const x=(v:number)=>30+(v-x0)/(x1-x0)*650,y=(v:number)=>365-(v-y0)/(y1-y0)*330;
 const profiles=data.profiles.filter(r=>r.view==='con_construccion').sort((a,b)=>Number(b.n)-Number(a.n));
 const small=Number(profiles[1].cluster);
 return <><div className="pitch-map-layout"><div><svg viewBox="0 0 710 400" role="img" aria-label="Proyección aproximada de 292 piezas: grupo de 270 y grupo de 22; Huánuco como punto dorado de referencia">{[0,1,2,3].map(i=><g key={i}><line x1="30" x2="680" y1={35+i*110} y2={35+i*110} stroke="#e0e5d7"/><line x1={30+i*650/3} x2={30+i*650/3} y1="35" y2="365" stroke="#e0e5d7"/></g>)}{points.map(p=><circle key={p.q} cx={x(p.x)} cy={y(p.y)} r="3.6" fill={p.cluster===small?'#a5583c':'#768b63'} opacity=".8"><title>{p.q}</title></circle>)}<circle cx={x(ref.x)} cy={y(ref.y)} r="3.6" fill="#b18a36"><title>Huánuco · referencia virtual parcial</title></circle></svg><div className="pitch-map-legend"><span><i style={{background:'#768b63'}}/>270 piezas</span><span><i style={{background:'#a5583c'}}/>22 piezas</span><span><i style={{background:'#b18a36'}}/>Huánuco · referencia</span></div></div><div className="pitch-map-summary"><span className="pitch-label">¿QUÉ DISTINGUE AL GRUPO DE 22?</span>{[['mult10_fraction','Cantidades múltiplos de 10'],['adjacent_pair_fraction','Pares vecinos semejantes']].map(([key,label])=><div className="pitch-group-stat" key={key}><span>{label}</span><div><strong>{format(Number(profiles[1][key])*100)} %</strong><small>frente a {format(Number(profiles[0][key])*100)} % en el otro grupo</small></div></div>)}<p>Incluye <strong>QU0168</strong> y <strong>QU0184</strong>.</p></div></div><p className="pitch-caption">Medianas entre piezas con el dato. Vista de 13 rasgos, incluidos amarre y giro. El mapa 2D es aproximado; grupos calculados antes de proyectar. Huánuco se añade con cobertura parcial, sin grupo asignado.</p></>;
}
export function CandidatesSlide({journey}:{journey:JourneyData}){
 const clues=['Señal numérica y constructiva','Cabecera y detalle de hijas','Archivo vinculado de Leymebamba','Reparto y construcción','Combinación de rasgos textiles'];
 const limits=['Depende de la dirección de nudos','No identifica los servicios','Vínculo físico ≠ suma entre piezas','Selección sensible','Selección más sensible'];
 return <><div className="pitch-five">{candidates.map((q,i)=>{const r=journey.candidates.find(r=>r.quipu_id===q)!;return <div key={q}><span className="pitch-label">{String(i+1).padStart(2,'0')}</span><h3>{q}</h3><p>{clues[i]}</p><div className="pitch-retention"><strong>{r.top5_en_18_configs}</strong><span>configuraciones<br/>entre los cinco</span></div><small>{limits[i]}</small></div>;})}</div><p className="pitch-caption">Selección anterior de H-003, no un nuevo ranking obtenido del mapa. Persistir en una lista no equivale a significación estadística ni pertenencia histórica.</p></>;
}
export function ValidationSlide({journey,data}:{journey:JourneyData;data:SlideEvidence}){
 const rows=validationRows(journey,data);const selected=['triples','QU0168','top5'].map(id=>rows.find(r=>r.id===id)!);
 const labels=['Tríos iguales','Reparto de QU0168','Cinco candidatos'];
 const tests=['Reagrupar + corregir comparaciones','Mezclar cantidades / conservar grupos','18 configuraciones + retirar S/Z de nudos'];
 return <><table className="pitch-validation"><thead><tr><th>Hipótesis</th><th>Control</th><th>Resultado</th></tr></thead><tbody>{selected.map((r,i)=><tr key={r.id}><td>{labels[i]}</td><td>{tests[i]}</td><td className={r.kind}>{r.kind==='supported'?<Check size={20}/>:<CircleHelp size={20}/>}<span>{i===0?'Conserva señal':i===1?'Depende del control':'Parcial, según la pieza'}</span></td></tr>)}</tbody></table><p className="pitch-closing">Reconocemos relaciones.<br/><span>El significado histórico sigue abierto.</span></p><p className="pitch-caption">Los controles respaldan afirmaciones concretas bajo sus condiciones. No prueban una traducción ni una función histórica compartida.</p></>;
}

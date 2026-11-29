import { useId } from 'react';
import type { AtlasEvidence } from './ResearchAtlas';
const format=(v:number,digits=3)=>v.toLocaleString('es',{maximumFractionDigits:digits});

export function ClusterSelectionChart({data,view}:{data:AtlasEvidence;view:'estructura'|'con_construccion'}) {
  const rows=data.grid.filter(r=>r.view===view), summary=data.execution.summaries.find(r=>r.view===view)!;
  const chosen=rows.find(r=>r.method===summary.method&&Number(r.K_requested)===summary.K&&r.admissible==='True');
  const x=(k:number)=>65+(k-2)/6*590,y=(v:number)=>235-v/.55*195;
  const profiles=data.profiles.filter(r=>r.view===(view==='estructura'?'estructura_exploratoria':view)).sort((a,b)=>Number(b.n)-Number(a.n));
  return <section className="cluster-selection-lesson">
    <h4>Primero probamos cuántos grupos formar. Después dibujamos el mapa.</h4>
    <p>Cada punto del gráfico representa <strong>una partición completa de las mismas 292 piezas</strong>. Probamos dividirlas en 2, 3… hasta 8 grupos, con dos métodos: 14 alternativas en total.</p>
    <div className="cluster-selection-flow"><span>292 piezas</span><span aria-hidden="true">→</span><span>14 alternativas</span><span aria-hidden="true">→</span><strong>{chosen?`Elegida: ${summary.K} grupos`:'Ninguna cumple el filtro principal'}</strong></div>
    <figure className="atlas-grid-chart"><svg viewBox="0 0 710 320" role="img" aria-label={`Cada punto evalúa una partición completa, de 2 a 8 grupos. ${chosen?'Elegida: average con 2 grupos.':'No hay partición admisible en la vista base.'} El mínimo de ocho piezas por grupo es una condición distinta.`}>
      {[0,.1,.2,.3,.4,.5].map(v=><g key={v}><line x1="65" x2="655" y1={y(v)} y2={y(v)} stroke="#e1e5d9"/><text x="52" y={y(v)+4} textAnchor="end" className="atlas-svg-small">{format(v,1)}</text></g>)}
      <text transform="translate(14 147) rotate(-90)" textAnchor="middle" className="atlas-svg-small">Separación media (silhouette)</text>
      {['average','complete'].map((method,i)=><g key={method}><polyline points={rows.filter(r=>r.method===method).map(r=>`${x(Number(r.K_requested))},${y(Number(r.silhouette))}`).join(' ')} fill="none" stroke={i?'#a5583c':'#768b63'} strokeWidth="2"/>{rows.filter(r=>r.method===method).map(r=><circle key={r.K_requested} cx={x(Number(r.K_requested))} cy={y(Number(r.silhouette))} r="5" fill={r.admissible==='True'?(i?'#a5583c':'#768b63'):'#fffefa'} stroke={i?'#a5583c':'#768b63'} strokeWidth="2"><title>{`${method}: dividir todas las piezas en ${r.K_requested} grupos; silhouette ${format(Number(r.silhouette))}; el grupo menor contiene ${r.min_size} piezas; ${r.admissible==='True'?'cumple':'no cumple'} el mínimo.`}</title></circle>)}</g>)}
      {chosen&&<g><circle cx={x(Number(chosen.K_requested))} cy={y(Number(chosen.silhouette))} r="11" fill="none" stroke="#283128" strokeWidth="2"/><text x={x(Number(chosen.K_requested))+17} y={y(Number(chosen.silhouette))-15} className="atlas-svg-copy">Elegida: {chosen.K_requested} grupos</text></g>}
      {[2,3,4,5,6,7,8].map(k=><text key={k} x={x(k)} y="259" textAnchor="middle" className="atlas-svg-small">{k}</text>)}<text x="355" y="301" textAnchor="middle" className="atlas-svg-small">Número de grupos propuesto en cada ensayo (K)</text>
    </svg><div className="atlas-legend"><span><i style={{background:'#768b63'}}/>Average · enlace promedio</span><span><i style={{background:'#a5583c'}}/>Complete · enlace máximo</span></div><div className="cluster-size-rule"><span>● Todos los grupos tienen al menos 8 piezas.</span><span>○ Algún grupo tiene menos de 8 piezas.</span></div><figcaption>El 8 de este filtro cuenta <strong>piezas dentro de cada grupo</strong>. El 8 del eje horizontal es otra cosa: probar una partición de todo el conjunto en ocho grupos.</figcaption></figure>
    <div className="atlas-reading"><strong>{chosen?`El mapa anterior muestra la opción elegida: ${profiles.map(r=>r.n).join(' + ')} piezas.`:'La vista base no produjo una partición que cumpliera el mínimo.'}</strong><p>{chosen?`Average con ${summary.K} grupos obtuvo la mayor separación entre las alternativas admisibles: silhouette = ${format(Number(summary.silhouette))}. No hace falta memorizar los miembros de las particiones descartadas para interpretar el mapa elegido.`:`El mapa de ${profiles.map(r=>r.n).join(' + ')} piezas se conserva como exploración al admitir grupos de seis. No sustituye la prueba principal ni recibe una p nueva al relajar ese filtro.`}</p></div>
    <details className="cluster-chart-details"><summary>Cómo leer silhouette y qué hacen los dos métodos</summary><p>Silhouette mide si cada pieza está más cerca de su propio grupo que de otro. Para cada pieza, a es su distancia media al grupo propio; b, la menor distancia media a otro grupo. Se calcula (b − a) ÷ máximo(a, b) y se promedia entre piezas.</p><p>Se aproxima a 1 cuando hay mayor separación; cerca de 0, los grupos se solapan; los valores negativos indican piezas más próximas a otro grupo. No es una probabilidad ni un porcentaje de pertenencia.</p><p>Average une grupos según la distancia promedio entre sus piezas. Complete usa la mayor de esas distancias. Probamos ambos: una separación visual mayor no basta si la alternativa incumple el tamaño mínimo.</p><p>Las etiquetas de los grupos solo pertenecen a cada partición. «Grupo 1» con K = 2 no designa necesariamente las mismas piezas que «Grupo 1» con K = 8.</p></details>
  </section>;
}

type NullBin={low:number;high:number;below:number;atOrAbove:number};
export function clusterNullBins(values:number[],observed:number) {
  const valid=values.filter(v=>Number.isFinite(v)&&v>=0);
  const max=Math.max(.1,Math.ceil(Math.max(observed,...valid)*10)/10);
  const bins:NullBin[]=Array.from({length:16},(_,i)=>({low:i*max/16,high:(i+1)*max/16,below:0,atOrAbove:0}));
  for(const value of valid) {
    const bin=bins[Math.min(15,Math.floor(value/max*16))];
    if(value>=observed)bin.atOrAbove++;else bin.below++;
  }
  return {bins,max,valid:valid.length,excluded:values.length-valid.length,extreme:valid.filter(v=>v>=observed).length};
}

export function ClusterNullHistogram({values,observed,adjustedP}:{values:number[];observed:number;adjustedP:number}) {
  const id=useId();const {bins,max,valid,excluded,extreme}=clusterNullBins(values,observed);
  const highest=Math.max(1,...bins.map(b=>b.below+b.atOrAbove));
  const top=Math.max(4,Math.ceil(highest/4)*4),x=(v:number)=>60+v/max*590,y=(n:number)=>215-n/top*155;
  const rawP=(extreme+1)/(values.length+1);
  return <section className="cluster-null-lesson"><h4>¿Las mezclas también separaban tanto los grupos?</h4>
    <p>La línea terracota marca la separación de los originales: <strong>{format(observed)}</strong>. Las barras cuentan cuántos controles produjeron cada nivel de separación. Cuanto más a la derecha, más separados quedaron sus grupos.</p>
    <figure className="atlas-distribution"><svg className="cluster-null-chart" viewBox="0 0 710 290" role="img" aria-labelledby={`${id}-title ${id}-desc`}><title id={`${id}-title`}>Separación original frente a controles del clustering</title><desc id={`${id}-desc`}>Se dibujan {valid} controles. Solo {extreme} de los {values.length} controles totales alcanzaron la separación original de {format(observed)}. Otros {excluded} no produjeron una partición admisible.</desc>
      {[0,1,2,3,4].map(i=><g key={i}><line x1="60" x2="650" y1={y(top*i/4)} y2={y(top*i/4)} stroke="#e2e5da"/><text x="48" y={y(top*i/4)+4} textAnchor="end" className="atlas-svg-small">{top*i/4}</text></g>)}
      {bins.map((bin,i)=><g key={i}><rect x={60+i*590/16+1} y={y(bin.below)} width={590/16-2} height={215-y(bin.below)} fill="#a4af94"><title>{`${format(bin.low)}–${format(bin.high)}: ${bin.below} controles por debajo del original`}</title></rect><rect x={60+i*590/16+1} y={y(bin.below+bin.atOrAbove)} width={590/16-2} height={bin.atOrAbove/top*155} fill="#a5583c"><title>{`${bin.atOrAbove} controles que igualan o superan el original`}</title></rect></g>)}
      <line x1={x(observed)} x2={x(observed)} y1="42" y2="220" stroke="#a5583c" strokeWidth="2"/><text x={Math.min(650,Math.max(240,x(observed)))} y="27" textAnchor="end" className="atlas-svg-copy">Original: {format(observed)}</text>
      {[0,1,2,3,4].map(i=><text key={i} x={x(max*i/4)} y="240" textAnchor="middle" className="atlas-svg-small">{format(max*i/4,2)}</text>)}
      <text transform="translate(15 138) rotate(-90)" textAnchor="middle" className="atlas-svg-small">Número de controles</text><text x="355" y="278" textAnchor="middle" className="atlas-svg-small">Separación entre grupos (silhouette media)</text>
    </svg><div className="atlas-legend"><span><i style={{background:'#a4af94'}}/>Menos separación que el original</span><span><i style={{background:'#a5583c'}}/>Igual o mayor separación</span></div><figcaption>Mostramos {valid} controles con una partición admisible. Los {excluded} restantes no la produjeron: cuentan en la prueba como controles que no alcanzan la separación original.</figcaption></figure>
    <div className="cluster-null-result"><strong>{extreme} de {values.length} controles</strong><p>alcanzaron una separación igual o mayor que la original. Tras corregir por las dos vistas evaluadas, <strong>p ajustada = {format(adjustedP)}</strong>.</p></div>
    <p className="caption">Esto apoya una organización entre familias de rasgos bajo este control. No demuestra dos géneros administrativos ni que los grupos sean estatal y local.</p>
    <details className="cluster-chart-details"><summary>Qué mezclamos y cómo calculamos la prueba</summary><p>Movemos familias completas de rasgos entre piezas con la misma disponibilidad de datos. Conservamos las relaciones internas de cada familia y las casillas desconocidas; rompemos las asociaciones entre familias distintas.</p><p>En cada control volvemos a probar los dos métodos y K = 2…8, y elegimos la mejor partición que cumpla el mínimo de ocho piezas por grupo. Así el control tiene las mismas oportunidades de selección que el original.</p><p>Con el ajuste de Monte Carlo, p = ({extreme} + 1) ÷ ({values.length} + 1) = {format(rawP)}. Después aplicamos Holm a las dos vistas: {format(adjustedP)}. La altura de una barra no es una probabilidad de que el género histórico sea correcto.</p></details>
  </section>;
}

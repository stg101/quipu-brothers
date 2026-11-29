import type { JourneyData } from './journey';

type Row=Record<string,string>;
export type ValidationEvidence={blocks:Row[];execution:{summaries:{view:string;p_holm2:number;ARI_mean:number}[]}};
export type ValidationRow={id:string;hypothesis:string;tests:string;result:string;kind:'supported'|'limited'|'unsupported'};
export function validationRows(journey:JourneyData,evidence:ValidationEvidence):ValidationRow[]{
 const result:ValidationRow[]=[];
 function pattern(id:string,hypothesis:string,family:string,cohort:string,nullName:string,tolerance:number,tests:string){
  const r=journey.bootcamp.find(r=>r.family===family&&r.cohort===cohort&&r.null===nullName&&Number(r.metric)===tolerance);
  if(!r)throw Error('Falta un contraste auditado para la tabla.');
  const passes=Number(r.p_holm_joint154_refined)<=.05;
  result.push({id,hypothesis,tests,result:passes?'Sí, bajo ese control':'No supera el control',kind:passes?'supported':'unsupported'});
 }
 pattern('triples','Los tríos iguales aparecen más de lo esperado por azar.','artesanos_tres_iguales','integras_conservadoras','agrupacion',0,'Reagrupar cantidades y corregir las 154 comparaciones.');
 pattern('trio-major','Tres iguales y una mayor se repiten más de lo esperado (margen del 10 %).','productores_tres_iguales_uno_mayor','integras_conservadoras','agrupacion',.1,'Reagrupar cantidades y corregir las 154 comparaciones.');
 pattern('state-pairs','Tres parejas de magnitudes distintas se repiten más de lo esperado (margen del 20 %).','tres_pares_estatales','todas_limpias','valores_ficha',.2,'Mezclar valores en cada pieza y corregir las 154 comparaciones.');
 const terminal=(t:number)=>journey.bootcamp.find(r=>r.family==='reserva_pareada_terminal'&&r.cohort==='todas_limpias'&&r.null==='valores_ficha'&&Number(r.metric)===t)!;
 const terminal10=Number(terminal(.1).p_holm_joint154_refined)<=.05,terminal5=Number(terminal(.05).p_holm_joint154_refined)<=.05;
 result.push({id:'terminal',hypothesis:'Las parejas de un extremo aparecen más de lo esperado.',tests:'Mezclar valores, comparar márgenes del 5 % y 10 %, y corregir múltiples pruebas.',result:terminal10&&!terminal5?'Sí al 10 %; no al 5 %':'Depende de la condición probada',kind:'limited'});
 for(const q of ['QU0168','QU0120']){
  const r=evidence.blocks.find(r=>r.q===q)!;
  const values=Number(r.p_holm_candidates_cords)<=.05,groups=Number(r.p_holm_candidates_groups)<=.05;
  result.push({id:q,hypothesis:`El reparto de ${q} se distingue de una coincidencia.`,tests:'Mezclar cantidades y mover grupos completos; repetir toda la búsqueda y corregir por candidatos.',result:values&&groups?'Sí, en ambos controles':values?'Solo al mezclar cantidades':'No, tras la corrección',kind:values&&groups?'supported':values?'limited':'unsupported'});
 }
 const color=journey.color_checks.filter(r=>r.cohorte==='todas_limpias'&&r.contraste.startsWith('pares_adyacentes_tol0__'));
 if(!color.length)throw Error('Faltan los contrastes cromáticos auditados.');
 const colorPasses=color.some(r=>Number(r.p_holm)<=.05);
 result.push({id:'color',hypothesis:'Los pares iguales se asocian con bicolores o moteados como pista general.',tests:'Reordenar colores conservando los números y corregir los contrastes cromáticos.',result:colorPasses?'Hay señal en algún contraste':'No se confirmó',kind:colorPasses?'limited':'unsupported'});
 const cluster=evidence.execution.summaries.find(r=>r.view==='con_construccion')!;
 const clusterPasses=cluster.p_holm2<=.05;
 result.push({id:'clusters',hypothesis:'La agrupación reúne relaciones entre rasgos que no explica su mezcla.',tests:'Permutar familias, repetir la selección de grupos y revisar submuestras y rasgos.',result:clusterPasses?'Sí, en la vista de 13 rasgos':'No supera el control',kind:clusterPasses?'supported':'unsupported'});
 const ids=['QU0552','QU0184','QU0242','QU0051','QU0032'];
 const candidates=ids.map(q=>journey.candidates.find(r=>r.quipu_id===q)!);
 const stable=candidates.every(r=>r.top5_en_18_configs==='18/18'&&Number(r.FWER_sin_SZ)<=.05);
 result.push({id:'top5',hypothesis:'Los cinco candidatos conservan su selección y respaldo al cambiar las decisiones.',tests:'Comparar 18 configuraciones y retirar la dirección S/Z de los nudos.',result:stable?'Sí, en las condiciones revisadas':'Parcial: depende de la pieza',kind:stable?'supported':'limited'});
 return result;
}

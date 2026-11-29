/** Contrasta los 60 balances de P1 con la evidencia vigente y la procedencia importada. */
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { currentEthnoHypotheses } from '../src/ethnoHypotheses';
import { validationRows } from '../src/validation';
import { ethnoSources, ethnoContexts } from '../src/ethnoSources';
const root=fileURLToPath(new URL('../../',import.meta.url));
const fixture=JSON.parse(execFileSync('python3',['-c',"import sys,json;sys.path.insert(0,'app/demo');from server import journey,similarity_story;print(json.dumps(dict(journey=journey(),evidence=similarity_story())))"],{cwd:root,encoding:'utf8',maxBuffer:8*1024*1024}));
const rows=currentEthnoHypotheses(fixture.journey,fixture.evidence),byId=Object.fromEntries(rows.map(r=>[r.id,r]));
assert.equal(rows.length,60);assert.equal(new Set(rows.map(r=>r.id)).size,60);
const source=readFileSync(new URL('../../historia/evidencia-datos.js',import.meta.url),'utf8');
const original=JSON.parse(source.slice(source.indexOf('=')+1).trim().replace(/;$/,''));
assert.deepEqual(rows.map(r=>r.id),original.filas.map((r:{id:string})=>r.id));
assert.equal(ethnoSources.filter(r=>r.family==='Modelo de Huánuco'||r.family.startsWith('Formas del modelo')).length,24);
for(const row of rows){
  assert.ok(row.title&&row.evidence&&row.limit&&row.result&&row.sources.length,row.id);
  assert.ok(ethnoContexts[row.context],row.id);
  assert.ok(row.sources.every(id=>/^(H-0\d\d|COBERTURA|SIMILARES|REPARTOS|SEPARADORES)$/.test(id)),row.id);
}
const mapped={N1:'triples',N2:'trio-major',N3:'state-pairs',N4:'terminal',N10:'color',P1:'QU0168',P2:'QU0120',P3:'clusters',R1:'top5'};
const validation=Object.fromEntries(validationRows(fixture.journey,fixture.evidence).map(r=>[r.id,r]));
for(const [id,key] of Object.entries(mapped)){
  assert.equal(byId[id].status,validation[key].kind,id);
  assert.equal(byId[id].result,validation[key].result,id);
}
for(const id of ['N1','N2','N3','N5','P3'])assert.equal(byId[id].status,'supported',id);
for(const id of ['N4','M1','P1'])assert.equal(byId[id].status,'limited',id);
for(const id of ['M4','N7','N8','N9','N10','P2','P4','P5'])assert.equal(byId[id].status,'unsupported',id);
for(const id of ['M6','M8','R6','N12'])assert.equal(byId[id].status,'open',id);
assert.ok(byId.N1.evidence.includes('34 de 296'));
assert.ok(byId.N4.evidence.includes('0,0308'));
assert.ok(byId.M4.evidence.includes('13 de 235'));
assert.ok(byId.P1.evidence.includes('0,0072'));
assert.ok(byId.P3.evidence.includes('0,012'));
const modified=structuredClone(fixture.journey);
const triple=modified.bootcamp.find((r:Record<string,string>)=>r.family==='artesanos_tres_iguales'&&r.cohort==='integras_conservadoras'&&r.null==='agrupacion'&&Number(r.metric)===0);
triple.p_holm_joint154_refined='0.5';
assert.equal(currentEthnoHypotheses(modified,fixture.evidence).find(r=>r.id==='N1')!.status,'unsupported');
console.log('60 hipótesis conciliadas; 24 del bloque de Huánuco + 36 complementarias. Casos de P1/P2 coherentes con P3; correcciones ordinales, márgenes, controles y pruebas no integradas preservados.');

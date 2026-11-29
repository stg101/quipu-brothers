/** Comprueba que la tabla didáctica conserva los resultados de las tablas auditadas. */
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { validationRows } from '../src/validation';

const root=fileURLToPath(new URL('../../',import.meta.url));
const fixture=JSON.parse(execFileSync('python3',['-c',
 "import sys,json;sys.path.insert(0,'app/demo');from server import journey,similarity_story;j=journey();e=similarity_story();print(json.dumps(dict(journey={k:j[k] for k in ['bootcamp','candidates','color_checks']},evidence=dict(blocks=e['blocks'],execution=dict(summaries=e['execution']['summaries'])))))"
],{cwd:root,encoding:'utf8',maxBuffer:4*1024*1024}));
const rows=validationRows(fixture.journey,fixture.evidence);
assert.equal(rows.length,9);
assert.equal(new Set(rows.map(r=>r.id)).size,9);
const byId=Object.fromEntries(rows.map(r=>[r.id,r]));
for(const id of ['triples','trio-major','state-pairs','clusters'])assert.equal(byId[id].kind,'supported',id);
for(const id of ['terminal','QU0168','top5'])assert.equal(byId[id].kind,'limited',id);
for(const id of ['QU0120','color'])assert.equal(byId[id].kind,'unsupported',id);
assert.equal(byId.terminal.result,'Sí al 10 %; no al 5 %');
assert.equal(byId.QU0168.result,'Solo al mezclar cantidades');
assert.equal(byId.QU0120.result,'No, tras la corrección');
assert.equal(byId.clusters.result,'Sí, en la vista de 13 rasgos');
assert.ok(fixture.journey.color_checks.length>0);
console.log('9 hipótesis verificadas contra resultados auditados: tabla de tres columnas y condiciones preservadas.');

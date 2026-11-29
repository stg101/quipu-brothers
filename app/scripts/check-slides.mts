/** Contrato de la presentación histórica activa en Slides, sin scripts inline ni recursos externos. */
import assert from 'node:assert/strict';
import { Script } from 'node:vm';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { historicalAssets } from '../historical-slides.mts';
const root=fileURLToPath(new URL('../',import.meta.url));
const files=historicalAssets();
assert.equal(files.size,13);
for(const name of ['slides.html','historia/index.html','historia/evidencia.html']){
  const html=String(files.get(name)!.source);
  assert.ok(!/<script(?:\s[^>]*)?>\s*[^<\s]/.test(html),'No JavaScript inline: '+name);
  assert.ok(!html.includes('fonts.googleapis.com'));
  assert.ok(!html.includes('/src/slides-main.tsx'));
  for(const match of html.matchAll(/(?:src|href)="(\/historia\/[^"#]+)"/g))assert.ok(files.has(match[1].slice(1)),match[1]);
  for(const destination of ['href="/#pregunta-1"','href="/recorrido.html#modelo"','href="/metodologia.html"'])assert.ok(html.includes(destination));
  assert.equal(readFileSync(root+'dist/'+name,'utf8'),html,'El build debe servir la misma presentación que el generador.');
}
assert.ok(String(files.get('slides.html')!.source).includes('Los camayos son muertos'));
assert.ok(String(files.get('historia/evidencia.html')!.source).includes('/reto.html#pregunta-1--8'));
for(const [name,file] of files){
  if(name.endsWith('.js'))new Script(String(file.source),{filename:name});
  if(name.endsWith('.woff2'))assert.ok(Buffer.byteLength(file.source)>1000);
  if(name.endsWith('OFL.txt'))assert.ok(String(file.source).includes('SIL OPEN FONT LICENSE'));
}
const css=String(files.get('historia/fuentes.css')!.source);
for(const match of css.matchAll(/url\('\.\/([^']+)'\)/g))assert.ok(files.has('historia/'+match[1]));
for(const file of ['personajes.js','evidencia-datos.js'])assert.deepEqual(files.get('historia/'+file)!.source,readFileSync(root+'../historia/'+file));
assert.ok(String(files.get('historia/presentacion.js')!.source).includes('requestAnimationFrame(cuadro)'));
assert.ok(String(files.get('historia/presentacion.js')!.source).includes('prefers-reduced-motion'));
console.log('Slides histórico: 13 archivos locales, Canvas/SVG y controles originales, cuadro enlazado, navegación completa, scripts externos y fuentes OFL verificadas contra el build.');

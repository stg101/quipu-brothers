/** Contrato del guion: tres minutos y una sola diapositiva por pregunta adicional. */
import assert from 'node:assert/strict';
import { slideDeck, talkSeconds } from '../src/slideDeck';
assert.equal(slideDeck.length,6);
assert.equal(talkSeconds,180);
assert.deepEqual(slideDeck.map(s=>s.question),[1,1,1,1,2,3]);
assert.equal(slideDeck.filter(s=>s.question===1).reduce((n,s)=>n+s.seconds,0),120);
assert.equal(slideDeck[4].seconds,30);
assert.equal(slideDeck[5].seconds,30);
assert.ok(slideDeck.every(s=>s.notes.length>0&&s.sources.length>0));
const words=slideDeck.reduce((n,s)=>n+s.notes.trim().split(/\s+/).length,0);
assert.ok(words>=300&&words<=410,`El guion tiene ${words} palabras; revisar para tres minutos.`);
console.log(`6 slides, 180 segundos: 120 para P1, 30 para P2 y 30 para P3. Guion: ${words} palabras.`);

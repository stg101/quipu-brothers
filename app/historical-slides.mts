import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import type { Plugin } from 'vite';

type Asset={source:string|Buffer;type:string};
const app=fileURLToPath(new URL('./',import.meta.url));
const history=fileURLToPath(new URL('../historia/',import.meta.url));
const nav='<nav class="app-history-nav" aria-label="Páginas de Quipu Brothers"><a href="/slides.html" aria-current="page">Slides</a><a href="/#pregunta-1">Reto</a><a href="/recorrido.html#modelo">Recorrido</a><a href="/metodologia.html">Metodología</a></nav>';
const navigationStyle=`.app-history-nav{position:fixed;z-index:20;top:10px;right:max(16px,5vw);display:flex;flex-wrap:wrap;gap:8px 16px;max-width:calc(100% - 32px);padding:7px 12px;background:#0b1124ed;border:1px solid #2d3858;border-radius:3px;font:400 12px/1.5 var(--dato);color:#dfe0e6}.app-history-nav a{color:inherit;text-decoration:none}.app-history-nav a[aria-current]{color:#e7b04a}.app-history-nav a:focus-visible{outline:2px solid #e7b04a;outline-offset:3px}.app-history-note{position:relative;z-index:8;max-width:1440px;margin:64px auto 0;padding-inline:max(16px,4vw);font:400 13px/1.6 var(--display);color:#b4bdd4}.app-history-note a{color:#e7b04a}`;

/** Integra las páginas sin alterar los cuatro originales ni habilitar scripts inline. */
export function historicalAssets():Map<string,Asset> {
  const files=new Map<string,Asset>();
  const add=(name:string,source:string|Buffer,type:string)=>files.set(name,{source,type});
  for(const [name,entry] of [['index.html','presentacion.js'],['evidencia.html','cuadro.js']]) {
    let html=readFileSync(history+name,'utf8');let scripts=0;
    html=html.replace(/<script>([\s\S]*?)<\/script>/g,(_,code:string)=>{
      scripts++;add(`historia/${entry}`,code,'text/javascript; charset=utf-8');
      return `<script src="/historia/${entry}"></script>`;
    });
    if(scripts!==1)throw Error(`Se esperaba un único script de presentación en ${name}.`);
    html=html.replace(/<link rel="stylesheet" href="https:\/\/fonts\.googleapis\.com\/[^\"]+">/g,'<link rel="stylesheet" href="/historia/fuentes.css">')
      .replaceAll('src="personajes.js"','src="/historia/personajes.js"')
      .replaceAll('src="evidencia-datos.js"','src="/historia/evidencia-datos.js"')
      .replaceAll('href="evidencia.html"','href="/historia/evidencia.html"')
      .replaceAll('href="index.html"','href="/slides.html"')
      .replace('</head>',`<style>${navigationStyle}</style></head>`)
      .replace('<body>','<body>'+nav+(name==='evidencia.html'?'<p class="app-history-note">Este cuadro conserva los cálculos de la presentación original. <a href="/reto.html#pregunta-1--8">Ver hipótesis actualizadas y sus límites en Pregunta 1 →</a></p>':''));
    add(`historia/${name}`,html,'text/html; charset=utf-8');
    if(name==='index.html')add('slides.html',html,'text/html; charset=utf-8');
  }
  for(const name of ['personajes.js','evidencia-datos.js'])add(`historia/${name}`,readFileSync(history+name),'text/javascript; charset=utf-8');
  const fonts=[
    ['@fontsource-variable/bricolage-grotesque','bricolage-grotesque-latin-wght-normal.woff2'],
    ['@fontsource/ibm-plex-mono','ibm-plex-mono-latin-400-normal.woff2'],
    ['@fontsource/ibm-plex-mono','ibm-plex-mono-latin-500-normal.woff2'],
  ];
  for(const [pkg,name] of fonts)add(`historia/fonts/${name}`,readFileSync(`${app}node_modules/${pkg}/files/${name}`),'font/woff2');
  for(const [pkg,name] of [['@fontsource-variable/bricolage-grotesque','bricolage-OFL.txt'],['@fontsource/ibm-plex-mono','ibm-plex-mono-OFL.txt']])add(`historia/fonts/${name}`,readFileSync(`${app}node_modules/${pkg}/LICENSE`),'text/plain; charset=utf-8');
  add('historia/fuentes.css',`@font-face{font-family:'Bricolage Grotesque';font-style:normal;font-display:swap;font-weight:200 800;src:url('./fonts/bricolage-grotesque-latin-wght-normal.woff2') format('woff2')}\n`+[400,500].map(weight=>`@font-face{font-family:'IBM Plex Mono';font-style:normal;font-display:swap;font-weight:${weight};src:url('./fonts/ibm-plex-mono-latin-${weight}-normal.woff2') format('woff2')}`).join('\n'),'text/css; charset=utf-8');
  return files;
}

export default function historicalSlides():Plugin {
  return {
    name:'quipu-historical-slides',
    generateBundle(){for(const [fileName,{source}] of historicalAssets())this.emitFile({type:'asset',fileName,source});},
    configureServer(server){
      let files=historicalAssets();
      server.watcher.add(history);
      server.watcher.on('change',path=>{if(path.startsWith(history)){files=historicalAssets();server.ws.send({type:'full-reload',path:'*'});}});
      server.middlewares.use((request,response,next)=>{
        const path=new URL(request.url||'/', 'http://localhost').pathname;
        const file=files.get(path==='/historia/'?'historia/index.html':path.slice(1));
        if(!file)return next();
        response.setHeader('Content-Type',file.type);response.setHeader('Cache-Control','no-store');response.end(file.source);
      });
    },
  };
}

import { lazy, Suspense, useEffect, useLayoutEffect, useRef, useState } from 'react';
import { ArrowDown, ArrowLeft, ArrowRight, ArrowUpRight, BookOpen, GitBranch } from 'lucide-react';
import { KnotLogo, Modal, type Research } from './components';
import { chapters, chapterForView, presentationRoute, type JourneyData } from './journey';
import { SourceContext, Sources } from './Story';
import HuanucoChapter from './HuanucoChapter';
import ResearchChapters from './ResearchChapters';
import BootcampChapters from './BootcampChapters';
import SimilarityChapters from './SimilarityChapters';
import Yupana from './yupana/Yupana';
import ContinueScroll from './ContinueScroll';
import SiteNav from './SiteNav';
const MarkdownDocument = lazy(() => import('./MarkdownDocument'));

function chapterFromHash() {
  const id = location.hash.slice(1).split('--')[0];
  const index = chapters.findIndex(chapter => chapter.id === id);
  return Math.max(0, index);
}

type Document = { id: string; path: string; body: string };
export default function App() {
  const [index, setIndex] = useState(chapterFromHash);
  const [presentation, setPresentation] = useState(() => new URLSearchParams(location.search).get('vista') === 'presentacion' && presentationRoute.some(id => id === chapters[chapterFromHash()].id));
  const [readingState, setReadingState] = useState<{ chapter: string; section: number } | null>(null);
  const [scrollStep, setScrollStep] = useState(0);
  const headerRef = useRef<HTMLElement>(null);
  const pendingEnd = useRef<string | null>(null);
  const [data, setData] = useState<Research | null>(null);
  const [journey, setJourney] = useState<JourneyData | null>(null);
  const [error, setError] = useState('');
  const [journeyError, setJourneyError] = useState('');
  const [source, setSource] = useState<string | null>(null);
  const [document, setDocument] = useState<Document | null>(null);
  const [sourceError, setSourceError] = useState('');
  const cache = useRef<Record<string, Document>>({});
  const chapter = chapterForView(chapters[index], presentation);
  const reading = readingState?.chapter === chapter.id ? readingState.section : -1;
  const readingTitle = reading === chapter.sections.length ? 'Fuentes y evidencia' : chapter.sections[reading] || chapter.period;
  const inPresentation = (id: string) => presentationRoute.some(item => item === id);
  const visibleChapters = presentation ? chapters.filter(item => inPresentation(item.id)) : [...chapters];
  const visibleIndex = visibleChapters.findIndex(item => item.id === chapter.id);
  const next = visibleChapters[visibleIndex + 1];
  const previous = visibleChapters[visibleIndex - 1];
  useLayoutEffect(() => {
    if (pendingEnd.current !== chapter.id) return;
    pendingEnd.current = null;
    window.scrollTo({top:window.document.documentElement.scrollHeight,behavior:'instant'});
  }, [chapter.id]);
  function switchView(short: boolean) {
    setPresentation(short);
    const url = new URL(location.href);
    if (short) url.searchParams.set('vista', 'presentacion');
    else url.searchParams.delete('vista');
    history.replaceState({}, '', url);
    if (short && !inPresentation(chapter.id)) navigate(0);
  }

  useEffect(() => {
    const controller = new AbortController();
    async function read(path: string) {
      const response = await fetch(path, { signal: controller.signal });
      const body = await response.json();
      if (!response.ok) throw Error(body.error || 'No se pudo leer la evidencia local.');
      return body;
    }
    read('/api/research').then(body => {
      if (!body.matches?.length) throw Error('No hay coincidencias en el corpus local.');
      setData(body);
    }).catch(e => { if (e.name !== 'AbortError') setError(e.message); });
    read('/api/journey').then(setJourney).catch(e => {
      if (e.name !== 'AbortError') setJourneyError(e.message);
    });
    return () => controller.abort();
  }, []);

  useEffect(() => {
    const handleHistory = () => {
      const id = location.hash.slice(1).split('--')[0];
      const target = chapters.findIndex(item => item.id === id);
      // Anclas generales como #main no deben cambiar el capítulo que se lee.
      if (target >= 0) { if (!location.hash.includes('--')) window.scrollTo({top:0,behavior:'instant'}); setIndex(target); if (!inPresentation(chapters[target].id)) setPresentation(false); }
      if (inPresentation(id)) setPresentation(new URLSearchParams(location.search).get('vista') === 'presentacion');
    };
    // Conserva el capítulo de la URL si cambia el orden durante una recarga de Vite.
    handleHistory();
    window.addEventListener('hashchange', handleHistory);
    window.addEventListener('popstate', handleHistory);
    return () => {
      window.removeEventListener('hashchange', handleHistory);
      window.removeEventListener('popstate', handleHistory);
    };
  }, [chapters]);
  useEffect(() => {
    let previousY = window.scrollY;
    let lastAdvance = -Infinity;
    const advanceOnScroll = () => {
      const currentY = window.scrollY;
      const moved = currentY !== previousY;
      previousY = currentY;
      const now = performance.now();
      if (moved && now-lastAdvance >= 300) {
        lastAdvance = now;
        setScrollStep(step => step+1);
      }
    };
    window.addEventListener('scroll', advanceOnScroll, {passive:true});
    return () => window.removeEventListener('scroll', advanceOnScroll);
  }, []);

  useEffect(() => {
    window.document.title = `${chapter.title} · Quipu Brothers`;
    const sections = [...window.document.querySelectorAll('.story-section, .chapter-sources')];
    let frame = 0;
    const updateReading = () => {
      frame = 0;
      const boundary = (headerRef.current?.getBoundingClientRect().height || 84) + 64;
      let section = -1;
      sections.forEach((element, i) => {if (element.getBoundingClientRect().top <= boundary) section = i;});
      const sources = sections[sections.length-1];
      if (sources && sources.getBoundingClientRect().top < window.innerHeight && window.scrollY+window.innerHeight >= window.document.documentElement.scrollHeight-3) section = sections.length-1;
      setReadingState(previous => previous?.chapter === chapter.id && previous.section === section ? previous : {chapter:chapter.id,section});
    };
    const schedule = () => {if (!frame) frame = requestAnimationFrame(updateReading);};
    schedule();
    window.addEventListener('scroll', schedule, {passive:true});
    window.addEventListener('resize', schedule);
    return () => {
      cancelAnimationFrame(frame);
      window.removeEventListener('scroll', schedule);
      window.removeEventListener('resize', schedule);
    };
  }, [chapter.id, chapter.title]);

  useEffect(() => {
    if (!source) return;
    setSourceError('');
    setDocument(cache.current[source] || null);
    if (cache.current[source]) return;
    const controller = new AbortController();
    fetch(`/api/findings/${source}`, { signal: controller.signal }).then(async response => {
      if (!response.ok) throw Error('No se pudo abrir el hallazgo original.');
      return response.json();
    }).then(body => { cache.current[source] = body; setDocument(body); })
      .catch(e => { if (e.name !== 'AbortError') setSourceError(e.message); });
    return () => controller.abort();
  }, [source]);

  function navigate(next: number, landing: 'start' | 'end' = 'start') {
    pendingEnd.current = landing === 'end' ? chapters[next].id : null;
    history.pushState({}, '', `#${chapters[next].id}`);
    setIndex(next);
    if (landing === 'start') window.scrollTo({ top: 0, behavior: 'instant' });
    window.document.getElementById('main')?.focus({ preventScroll: true });
  }

  return <SourceContext.Provider value={setSource}>
    <a className="skip" href="#main" onClick={event => {
      event.preventDefault();
      window.document.getElementById('main')?.focus({ preventScroll: true });
      window.scrollTo({ top: 0, behavior: 'instant' });
    }}>Ir al contenido</a>
    <aside className="sidebar">
      <a href="#modelo" onClick={e => { e.preventDefault(); navigate(0); }} className="brand" aria-label="Quipu Brothers, inicio"><KnotLogo/><span>quipu<strong>brothers</strong></span></a>
      <div className="side-label mono">EL HILO DE NUESTRA<br/>INVESTIGACIÓN</div>
      <div className="view-switch" role="group" aria-label="Extensión del recorrido"><button aria-pressed={presentation} onClick={()=>switchView(true)}>Presentación breve</button><button aria-pressed={!presentation} onClick={()=>switchView(false)}>Recorrido completo</button></div>
      <nav className="timeline" aria-label="Orden explicativo de la investigación">
        {visibleChapters.map((item, i) => <button key={item.id} className={`step ${item.id===chapter.id?'active':''}`} onClick={()=>navigate(chapters.indexOf(item))} aria-current={item.id===chapter.id?'page':undefined}><span className="step-dot mono">{String(i+1).padStart(2,'0')}</span><span>{chapterForView(item,presentation).title}<small>{chapterForView(item,presentation).period}</small></span></button>)}
      </nav>
      <div className="side-bottom"><GitBranch size={23} strokeWidth={1.4}/><p>Orden explicativo.<br/>No cronología de trabajo.</p><span className="mono">QUIPU BROTHERS · 2026</span></div>
    </aside>
    <main id="main" tabIndex={-1}>
      <header className="topbar site-header" ref={headerRef}>
        <div className="reading-context"><span className="mono">{String(visibleIndex+1).padStart(2,'0')} · {chapter.title}</span><strong>{readingTitle}</strong></div>
        <div className="topbar-actions"><SiteNav current="recorrido"/><a href={`#${chapter.id}--sources`} aria-label="Ver las fuentes de este capítulo"><BookOpen size={17}/><span>Ver las fuentes</span></a><div className="topbar-yupana" title="Yupana · acompaña el desplazamiento"><Yupana compact stepKey={`scroll:${scrollStep}`}/></div></div>
      </header>
      <article key={chapter.id} className="chapter" aria-labelledby="chapter-title">
        {previous && <ContinueScroll direction="up" title={chapterForView(previous,presentation).title} onContinue={()=>navigate(chapters.indexOf(previous),'end')}/>}
        <div className="chapter-intro"><div className="eyebrow mono"><span className="accent-dot"/>CAPÍTULO {String(visibleIndex+1).padStart(2,'0')} · {chapter.period.toUpperCase()}</div><h1 id="chapter-title">{chapter.heading}</h1><p className="chapter-lead">{chapter.intro}</p><a className="start-reading" href={`#${chapter.id}--0`}><ArrowDown size={18}/>Seguir el razonamiento</a></div>
        <nav className="chapter-contents" aria-label="Partes de este capítulo">{chapter.sections.map((section,i)=><a href={`#${chapter.id}--${i}`} key={section} className={reading===i?'current':''} aria-current={reading===i?'location':undefined}><span>{String(i+1).padStart(2,'0')}</span>{section}</a>)}</nav>
        {chapter.id==='repartos'||chapter.id==='familias'?<SimilarityChapters chapter={chapter.id} journey={journey}/>:chapter.id==='huanuco'?<HuanucoChapter data={data} error={error}/>:['modelo','patrones','alcance'].includes(chapter.id)?<BootcampChapters chapter={chapter.id} data={journey} error={journeyError}/>:<ResearchChapters chapter={chapter.id} data={journey} error={journeyError}/>}
        <section className="chapter-transition"><span className="eyebrow mono">{next ? 'LA SIGUIENTE PREGUNTA' : 'LO QUE SIGUE ABIERTO'}</span><p>{chapter.bridge}</p>{next?<button className="primary next-chapter" onClick={()=>navigate(chapters.indexOf(next))}>Continuar: {chapterForView(next,presentation).title}<ArrowRight size={19}/></button>:presentation&&<button className="primary" onClick={()=>{ switchView(false); navigate(chapters.findIndex(c=>c.id==='huanuco')); }}>Explorar toda la evidencia</button>}</section>
        <section id={`${chapter.id}--sources`} className="chapter-sources"><h2>De dónde viene este capítulo</h2><p>Aquí puedes abrir la explicación histórica y los informes que respaldan este capítulo. Incluyen qué comparamos, cómo repetimos las pruebas y qué dudas siguen abiertas.</p><Sources ids={chapter.sources}/><p className="caption">Cada documento conserva método, tamaño de muestra, incertidumbre y pasos de reproducción. El corpus oficial se lee localmente.</p></section>
        <footer><span>QUIPU BROTHERS</span><div>{previous&&<button onClick={()=>navigate(chapters.indexOf(previous))}><ArrowLeft size={16}/>Capítulo anterior</button>}<span className="mono">{String(visibleIndex+1).padStart(2,'0')} / {String(visibleChapters.length).padStart(2,'0')}</span></div></footer>
        {next && <ContinueScroll title={chapterForView(next,presentation).title} onContinue={()=>navigate(chapters.indexOf(next))}/>}
      </article>
    </main>
    <Modal open={source!==null} close={()=>setSource(null)} label="Documento de evidencia"><span className="eyebrow mono">FUENTE · {source}</span><h2>{source==='BOOTCAMP'?'Cómo se reconstruyó el modelo de Huánuco.':'El hallazgo, con sus límites.'}</h2>{document?<><p className="source-path">{document.path}</p><Suspense fallback={<p role="status">Preparando la lectura…</p>}><MarkdownDocument body={document.body} path={document.path} onSource={setSource}/></Suspense></>:<p role="status">{sourceError||'Abriendo el documento del repositorio…'}</p>}</Modal>
  </SourceContext.Provider>;
}

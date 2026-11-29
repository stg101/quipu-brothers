import { useEffect, useRef, useState } from 'react';
import { ArrowDown, ArrowLeft, ArrowRight, ArrowUpRight, BookOpen, GitBranch } from 'lucide-react';
import { KnotLogo, Modal, type Research } from './components';
import { chapters, type JourneyData } from './journey';
import { SourceContext, Sources } from './Story';
import HuanucoChapter from './HuanucoChapter';
import ResearchChapters from './ResearchChapters';

function chapterFromHash() {
  const id = location.hash.slice(1).split('--')[0];
  const index = chapters.findIndex(chapter => chapter.id === id);
  return Math.max(0, index);
}

type Document = { id: string; path: string; body: string };
export default function App() {
  const [index, setIndex] = useState(chapterFromHash);
  const [reading, setReading] = useState(0);
  const [data, setData] = useState<Research | null>(null);
  const [journey, setJourney] = useState<JourneyData | null>(null);
  const [error, setError] = useState('');
  const [journeyError, setJourneyError] = useState('');
  const [source, setSource] = useState<string | null>(null);
  const [document, setDocument] = useState<Document | null>(null);
  const [sourceError, setSourceError] = useState('');
  const cache = useRef<Record<string, Document>>({});
  const chapter = chapters[index];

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
      if (target >= 0) setIndex(target);
    };
    window.addEventListener('hashchange', handleHistory);
    window.addEventListener('popstate', handleHistory);
    return () => {
      window.removeEventListener('hashchange', handleHistory);
      window.removeEventListener('popstate', handleHistory);
    };
  }, []);
  useEffect(() => {
    window.document.title = `${chapter.title} · Quipu Brothers`;
    setReading(0);
    const observer = new IntersectionObserver(entries => {
      for (const entry of entries) if (entry.isIntersecting) {
        setReading(Number(entry.target.id.split('--')[1]));
      }
    }, { rootMargin: '-8% 0px -65% 0px', threshold: 0 });
    window.document.querySelectorAll('.story-section').forEach(element => observer.observe(element));
    return () => observer.disconnect();
  }, [chapter.id]);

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

  function navigate(next: number) {
    history.pushState({}, '', `#${chapters[next].id}`);
    setIndex(next);
    window.scrollTo({ top: 0, behavior: 'instant' });
    window.document.getElementById('main')?.focus({ preventScroll: true });
  }

  return <SourceContext.Provider value={setSource}>
    <a className="skip" href="#main" onClick={event => {
      event.preventDefault();
      window.document.getElementById('main')?.focus({ preventScroll: true });
      window.scrollTo({ top: 0, behavior: 'instant' });
    }}>Ir al contenido</a>
    <aside className="sidebar">
      <a href="#huanuco" onClick={e => { e.preventDefault(); navigate(0); }} className="brand" aria-label="Quipu Brothers, inicio"><KnotLogo/><span>quipu<strong>brothers</strong></span></a>
      <div className="side-label mono">EL HILO DE NUESTRA<br/>INVESTIGACIÓN</div>
      <nav className="timeline" aria-label="Etapas reales de la investigación">
        {chapters.map((item, i) => <button key={item.id} className={`step ${i===index?'active':''}`} onClick={()=>navigate(i)} aria-current={i===index?'page':undefined}><span className="step-dot mono">{String(i+1).padStart(2,'0')}</span><span>{item.title}<small>{item.period}</small></span></button>)}
      </nav>
      <div className="side-bottom"><GitBranch size={23} strokeWidth={1.4}/><p>Una pregunta cambia<br/>la siguiente.</p><span className="mono">QUIPU BROTHERS · 2026</span></div>
    </aside>
    <main id="main" tabIndex={-1}>
      <header className="topbar"><span className="mono">CUERDAS, PISTAS Y PREGUNTAS</span><a href={`#${chapter.id}--sources`}><BookOpen size={17}/>Ver las fuentes</a></header>
      <article key={chapter.id} className="chapter" aria-labelledby="chapter-title">
        <div className="chapter-intro"><div className="eyebrow mono"><span className="accent-dot"/>CAPÍTULO {String(index+1).padStart(2,'0')} · {chapter.period.toUpperCase()}</div><h1 id="chapter-title">{chapter.heading}</h1><p className="chapter-lead">{chapter.intro}</p><a className="start-reading" href={`#${chapter.id}--0`}><ArrowDown size={18}/>Seguir el razonamiento</a></div>
        <nav className="chapter-contents" aria-label="Partes de este capítulo">{chapter.sections.map((section,i)=><a href={`#${chapter.id}--${i}`} key={section} className={reading===i?'current':''} aria-current={reading===i?'location':undefined}><span>{String(i+1).padStart(2,'0')}</span>{section}</a>)}</nav>
        {chapter.id==='huanuco'?<HuanucoChapter data={data} error={error}/>:<ResearchChapters chapter={chapter.id} data={journey} error={journeyError}/>}
        <section className="chapter-transition"><span className="eyebrow mono">LA PREGUNTA QUE SIGUIÓ</span><p>{chapter.bridge}</p>{index<chapters.length-1&&<button className="primary next-chapter" onClick={()=>navigate(index+1)}>Continuar: {chapters[index+1].title}<ArrowRight size={19}/></button>}</section>
        <section id={`${chapter.id}--sources`} className="chapter-sources"><h2>De dónde viene este capítulo</h2><p>Este capítulo reúne las preguntas de esa ronda y los resultados revisados que conservamos hoy. En los hallazgos puedes consultar qué se probó, con qué datos y dónde termina la evidencia.</p><Sources ids={chapter.sources}/><p className="caption">Cada documento conserva método, tamaño de muestra, incertidumbre y pasos de reproducción. El corpus oficial se lee localmente.</p></section>
        <footer><span>QUIPU BROTHERS</span><div>{index>0&&<button onClick={()=>navigate(index-1)}><ArrowLeft size={16}/>Capítulo anterior</button>}<span className="mono">{String(index+1).padStart(2,'0')} / {String(chapters.length).padStart(2,'0')}</span></div></footer>
      </article>
    </main>
    <Modal open={source!==null} close={()=>setSource(null)} label="Hallazgo original del equipo"><span className="eyebrow mono">EVIDENCIA ORIGINAL · {source}</span><h2>El hallazgo, con sus límites.</h2>{document?<><p className="source-path">{document.path}</p><pre className="source-document">{document.body}</pre></>:<p role="status">{sourceError||'Abriendo el documento del repositorio…'}</p>}</Modal>
  </SourceContext.Provider>;
}

import { useState } from 'react';
import { ArrowUpRight, Check, ChevronDown, RotateCcw, Search, Shuffle } from 'lucide-react';
import { fmt, GroupDrawing, Modal, type Candidate, type Research, type View } from './components';
import { Bars, Choices, Sources, StorySection, Takeaway, Unavailable } from './Story';

function scaleOf(groups: Research['reference'][]) {
  return Math.max(.01, ...groups.flatMap(row => {
    const sum = row.reduce((n, g) => n+g.total, 0);
    return row.map(g => g.total/sum);
  }));
}

function Model({ data }: { data: Research }) {
  const [selected, setSelected] = useState<number | null>(null);
  const [view, setView] = useState<View>('cords');
  const group = selected === null ? null : data.reference[selected];
  const activities = ['Extractores', 'Tejedores finos', 'Pastores', 'Productores de alimentos', 'Cazadores', 'Artesanos'];
  return <div className="exhibit"><div className="exhibit-header"><div><h3>Huánuco: el tramo que comparamos</h3><p>Cuerdas 7–21 del CSV oficial, reunidas en seis grupos por color.</p></div>{!data.summary_only && <Choices items={['Cuerdas', 'Cantidades']} value={view === 'cords' ? 0 : 1} onChange={n => setView(n ? 'values' : 'cords')} label="Representación del modelo"/>}</div><GroupDrawing groups={data.reference} view={view} selected={selected} onSelect={i => setSelected(i)} id="model-introduction" scale={scaleOf([data.reference])}/><div className="explore-detail" aria-live="polite">{group ? <><strong>{activities[selected!]} · {fmt(group.total)}</strong><p>{data.summary_only ? `Total agregado de ${group.cord_count} cuerdas: ${fmt(group.total)}` : `${group.cords.map(c => fmt(c.value!)).join(' + ')} = ${fmt(group.total)}`}. Esta actividad pertenece a la interpretación del modelo histórico; no la hemos identificado en las mismas posiciones de otros quipus.</p></> : <p><strong>Toca un grupo.</strong> El modelo los relaciona con actividades como tejer, pastorear o producir alimentos. Puedes ver cómo se construye cada cantidad.</p>}</div><p className="caption">Actividades según el resumen de la presentación oficial. Esquema del registro: colores aproximados; longitudes y posiciones físicas de nudos no reconstruidas.</p></div>;
}

function MatchExplorer({ data, candidate, onCandidate }: { data: Research; candidate: Candidate; onCandidate: (index: number) => void }) {
  const [view, setView] = useState<View>('cords');
  const [selected, setSelected] = useState<number | null>(null);
  const [picker, setPicker] = useState(false);
  const [query, setQuery] = useState('');
  const results = data.matches.map((q, index) => ({ ...q, index })).filter(q => `${q.quipu_id} ${q.alias || ''} ${q.provenance || ''}`.toLowerCase().includes(query.toLowerCase()));
  const scale = scaleOf([data.reference, candidate.groups]);
  const a = selected === null ? null : data.reference[selected];
  const b = selected === null ? null : candidate.groups[selected];
  return <><div className="exhibit match-explorer"><div className="exhibit-header"><div><h3>Dos registros, una distribución parecida</h3><p>Observa la posición de las cantidades grandes y pequeñas.</p></div>{!data.summary_only && <Choices items={['Cuerdas', 'Proporciones']} value={view === 'cords' ? 0 : 1} onChange={n => setView(n ? 'values' : 'cords')} label="Representación de la comparación"/>}</div>
    <div className="specimen"><div className="specimen-info"><span className="mono">REFERENCIA</span><h3>Huánuco</h3><p>Modelo etnohistórico</p></div><GroupDrawing groups={data.reference} view={view} selected={selected} onSelect={setSelected} id="match-reference" scale={scale}/></div>
    <div className="comparison-divider">Comparamos proporciones, no totales iguales</div>
    <div className="specimen"><div className="specimen-info"><span className="mono">CORPUS ARQUEOLÓGICO</span><button className="specimen-name" onClick={() => setPicker(true)} aria-haspopup="dialog">{candidate.quipu_id}<ChevronDown size={19}/></button><p>{candidate.alias} · {candidate.provenance || 'Procedencia no registrada'}</p><span className="caption">{candidate.reversed ? 'Tramo leído en sentido inverso' : 'Orden registrado'}</span></div><GroupDrawing groups={candidate.groups} view={view} selected={selected} onSelect={setSelected} id={`match-${candidate.quipu_id}`} scale={scale}/></div>
    <div className="explore-detail" aria-live="polite">{a && b ? <><strong>Posición {selected!+1}: {fmt(a.total)} frente a {fmt(b.total)}</strong><p>En {candidate.quipu_id}: {data.summary_only ? `${fmt(b.total)} en ${b.cord_count} cuerdas` : b.cords.map(c => c.value === null ? '?' : fmt(c.value)).join(' + ')}.{b.missing > 0 && ` Hay ${b.missing} valores sin registrar; el total mostrado es parcial.`}</p></> : <p><strong>Toca las cuerdas o cambia de registro.</strong> El selector contiene los {data.count} resultados de esta búsqueda, no los cinco candidatos seleccionados después.</p>}</div><div className="exhibit-bottom"><p className="caption">* Suma parcial si falta algún valor. La longitud dibujada no representa una medida física.</p><button className="secondary" onClick={() => setPicker(true)}><Search size={17}/>Explorar los {data.count} registros</button></div></div>
    <Modal open={picker} close={() => setPicker(false)} label="Explorar registros parecidos"><span className="eyebrow mono">LAS COINCIDENCIAS NUMÉRICAS</span><h2>Otro quipu, otra pista.</h2><label htmlFor="search">Busca por código, alias o procedencia</label><div className="search-field"><Search size={20}/><input id="search" type="search" value={query} onChange={e => setQuery(e.target.value)} placeholder="Por ejemplo: QU0465"/></div><p className="caption">{results.length} de {data.count} registros</p><div className="results">{results.map(q => <button key={`${q.quipu_id}-${q.record}`} onClick={() => { onCandidate(q.index); setSelected(null); setPicker(false); }}><div><strong>{q.quipu_id}</strong><span>{q.alias} · {q.provenance || 'Procedencia no registrada'}{q.record > 1 ? ` · Ficha ${q.record}` : ''}</span></div>{q.quipu_id === candidate.quipu_id && q.record === candidate.record ? <Check size={19}/> : <ArrowUpRight size={19}/>}</button>)}{!results.length && <p className="empty-results">No encontramos ese registro entre las coincidencias. Prueba otro código o procedencia.</p>}</div><p className="caption">Un parecido no demuestra que se registraran las mismas actividades.</p></Modal></>;
}

function ReorderExperiment({ candidate }: { candidate: Candidate }) {
  const [order, setOrder] = useState([0, 1, 2, 3, 4, 5]);
  const changed = order.some((v, i) => v !== i);
  const groups = order.map(i => candidate.groups[i]);
  const [selected, setSelected] = useState<number | null>(null);
  function shuffle() {
    const next = [...order];
    for (let i = next.length-1; i > 0; i--) { const j = Math.floor(Math.random()*(i+1)); [next[i], next[j]] = [next[j], next[i]]; }
    if (next.every((n, i) => n === order[i])) next.push(next.shift()!);
    setOrder(next); setSelected(null);
  }
  return <div className="exhibit reorder-experiment"><div className="exhibit-header"><div><h3>{candidate.quipu_id}: mismas cuerdas, otro orden</h3><p>Se mueve cada grupo entero. Su cantidad y sus datos faltantes se conservan.</p></div></div><div className={`record-label ${changed ? 'modified' : ''}`} aria-live="polite">{changed ? 'Copia reordenada de ejemplo' : candidate.reversed ? 'Orden de comparación · sentido inverso' : 'Orden registrado'}</div><GroupDrawing groups={groups} view="values" selected={selected} onSelect={setSelected} id={`shuffle-${candidate.quipu_id}`} scale={scaleOf([groups])}/><div className="exhibit-bottom"><p className="caption">Los números sobre las columnas indican su posición actual.</p><div className="action-row"><button className="primary" onClick={shuffle}><Shuffle size={18}/>Cambiar el orden</button><button className="icon-button restore-order" onClick={() => { setOrder([0, 1, 2, 3, 4, 5]); setSelected(null); }} disabled={!changed} aria-label="Restaurar el orden"><RotateCcw size={19}/></button></div></div><p className="caption">Este ejemplo ayuda a entender la prueba. El resultado científico de abajo procede de reordenar y volver a buscar en el corpus completo, no de este botón.</p></div>;
}

function Alternative({ data }: { data: Research }) {
  const [mode, setMode] = useState(0);
  const [selected, setSelected] = useState<number | null>(null);
  const groups = mode ? [...data.reference].sort((a, b) => b.total-a.total) : data.reference;
  return <div className="exhibit alternative-experiment"><div className="exhibit-header"><div><h3>Las mismas cantidades, otra explicación</h3><p>¿Hace falta el perfil exacto de Huánuco para encontrar coincidencias?</p></div><Choices items={['Perfil de Huánuco', 'De mayor a menor']} value={mode} onChange={setMode} label="Perfil usado como referencia"/></div><GroupDrawing groups={groups} view="values" selected={selected} onSelect={setSelected} id="alternative" scale={scaleOf([groups])}/><div className="explore-detail" aria-live="polite"><strong>{mode ? '61 registros coinciden con este perfil más sencillo.' : '52 registros coinciden con el perfil de Huánuco.'}</strong><p>{mode ? 'La distribución general de cantidades grandes y pequeñas puede explicar más parecidos que el orden específico del modelo.' : 'El perfil encuentra semejanzas. Para interpretarlas como las mismas seis categorías, tendría que distinguirse de otras explicaciones.'}</p></div><p className="caption">Resultados del barrido de H-001, con el mismo criterio de parecido y búsqueda en ambos sentidos. El selector no vuelve a ejecutar el análisis.</p></div>;
}

export default function HuanucoChapter({ data, error }: { data: Research | null; error: string }) {
  const [index, setIndex] = useState(0);
  const candidate = data?.matches[index];
  return <>
    <StorySection chapter="huanuco" index={0} title="Empezamos comparando las sumas de seis grupos." question="Al reunir las cantidades de cada categoría local obteníamos seis sumas. Buscamos otros tramos con una distribución parecida: cantidades grandes y pequeñas en posiciones semejantes. ¿Se conservaba esa distribución al cambiar los números?" source={['H-001']}>
      <p className="body-copy">Tradujimos esa idea a algo observable: seis grupos y la distribución de sus cantidades. No buscábamos seis números idénticos; buscábamos una forma de repartir el total.</p>
      {data ? <Model data={data}/> : <Unavailable error={error}/>}
      <Takeaway title="Era una hipótesis de partida.">Los nombres de las categorías proceden del modelo histórico. Todavía no teníamos evidencia para asignarlos a las cuerdas arqueológicas.</Takeaway>
    </StorySection>
    <StorySection chapter="huanuco" index={1} title="Sí encontramos parecidos." question="Al recorrer el corpus, aparecieron ventanas de seis grupos con una distribución similar. Podíamos localizar los grupos concretos y comparar sus proporciones." source={['H-001']}>
      {data && candidate ? <MatchExplorer data={data} candidate={candidate} onCandidate={setIndex}/> : <Unavailable error={error}/>}
      <Takeaway title="Una coincidencia se puede señalar.">Podemos mostrar qué grupos comparamos y qué valores faltan. Pero ver un parecido no responde todavía si era excepcional ni qué significaba.</Takeaway>
    </StorySection>
    <StorySection chapter="huanuco" index={2} title="¿El orden registrado tenía algo que ver?" question="Conservamos las cantidades y las cuerdas de cada grupo, pero cambiamos dónde aparecía cada grupo. Después repetimos la búsqueda." source={['H-001']}>
      {candidate ? <ReorderExperiment key={candidate.quipu_id+candidate.record} candidate={candidate}/> : <Unavailable error={error}/>}
      <div className="result-panel"><div><h3>Lo que ocurrió en el corpus completo</h3><p>Encontramos más coincidencias en los registros originales que al reordenar. Esa diferencia sí resistió los controles.</p></div><Bars unit="Registros con coincidencia" rows={[{label:'Orden registrado',value:52,accent:true},{label:'Al reordenar · media',value:22.093}]} max={60}/></div>
      <Takeaway title="El orden sí aportaba información.">No podíamos descartar todo como casualidad. Pero faltaba una pregunta más exigente: ¿esa información era propia de Huánuco?</Takeaway>
    </StorySection>
    <StorySection chapter="huanuco" index={3} title="Una explicación más sencilla encontraba aún más." question="Comparamos el perfil de Huánuco con las mismas seis cantidades ordenadas de mayor a menor. Si ambas funcionaban, el parecido podía señalar una jerarquía general." source={['H-001']}>
      {data ? <Alternative data={data}/> : <Unavailable error={error}/>}
      <Bars unit="Coincidencias con el mismo criterio" rows={[{label:'Perfil de Huánuco',value:52},{label:'De mayor a menor',value:61,accent:true}]} max={65}/>
      <Takeaway title="Una regularidad no es una firma exclusiva." kind="limit">El resultado apoyaba un orden de magnitudes, pero no una identificación de los seis oficios de Huánuco. Tampoco apareció un exceso con el perfil medio fiel por cuerda.</Takeaway>
    </StorySection>
    <StorySection chapter="huanuco" index={4} title="Cambiamos la pregunta, no los resultados." question="La primera búsqueda nos dejó una señal real y un límite claro. También dejó otros patrones que no superaron sus pruebas." source={['H-001']}>
      <InitialTests/>
      <Takeaway title="Así avanzó la investigación.">Dejamos de tratar un perfil parecido como una traducción. El capítulo de patrones muestra el orden canónico corregido y las pruebas locales y estatales. Esta búsqueda global conserva su propio criterio y universo. Después ampliamos la comparación por características, repartos y vecinos, sin exigir una copia del modelo.</Takeaway>
    </StorySection>
  </>;
}

function InitialTests() {
  const [selected, setSelected] = useState(0);
  const tests = [
    { name:'Orden de cantidades', result:'Una señal que se sostiene', text:'52 registros observados frente a unos 22 al reordenar. El orden importa, aunque no identifica por sí solo las categorías del modelo.' },
    { name:'El número seis', result:'No bastaba con contar hasta seis', text:'Tener seis grupos, seis cuerdas por grupo o seis franjas de color no mostró una preferencia robusta al controlar la dependencia entre grupos del mismo quipu.' },
    { name:'Dos mitades', result:'Era demasiado fácil encontrarlo', text:'En esta prueba inicial, una partición cercana a mitad y mitad aparecía al reordenar en el 83,3 % de las fichas. Esa señal aislada no distinguía el género. Después buscamos tramos entre grupos completos, rejillas porcentuales y separaciones físicas: otra hipótesis, con controles propios.' },
    { name:'Perfil medio por cuerda', result:'La predicción más fiel no mostró exceso', text:'Al comparar la cantidad media de las cuerdas con las medias del modelo, las coincidencias no fueron más frecuentes que en los controles.' },
    { name:'Alternancia de colores', result:'La alternancia no reprodujo la firma completa', text:'Encontramos ventanas de dos colores, pero no replicaban la secuencia de tamaños de los grupos del modelo. La seriación de periodo seis tampoco mostró un exceso frente a los controles.' },
  ];
  return <div className="exhibit"><h3>Qué aprendimos de estas primeras pruebas</h3><Choices items={tests.map(t=>t.name)} value={selected} onChange={setSelected} label="Pruebas iniciales"/><div className="explore-detail" aria-live="polite"><h3>{tests[selected].result}</h3><p>{tests[selected].text}</p></div><p className="caption">Más adelante volvimos a Huánuco con otras hipótesis y controles. Las pruebas dedicadas y la referencia corregida están en «Contrastar las relaciones».</p></div>;
}

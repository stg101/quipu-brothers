import { useState } from 'react';
import { ArrowRight, Check, Minus, Search } from 'lucide-react';
import { motion, useReducedMotion } from 'motion/react';
import { CordStroke } from './components';
import { Bars, Choices, StorySection, Takeaway, Unavailable } from './Story';
import type { JourneyData } from './journey';
import './question-one.css';
import VectorStructure from './VectorStructure';
import { stateServiceLabels, stateServiceDetails } from './modelServices';
import { CategoryErrorHelp, CategoryValidationHelp } from './CategoryExplanations';
import EthnoHypotheses from './EthnoHypotheses';
import { AuditedRelations, CandidateLedger, CategoryOverview, ClusterDiagnostics, ClusterMap, CoverageChart, RepartitionAudit } from './ResearchAtlas';

import { useSimilarityEvidence, type SimilarityEvidence as Evidence } from './similarityEvidence';
const n = (v: number | string) => Number(v).toLocaleString('es', { maximumFractionDigits: 2 });
const pct = (v: number | string) => `${n(Number(v) * 100)} %`;
const chapter = 'pregunta-1';

export function Cords({ values, factor, labels, details }: { values: number[]; factor: number; labels: string[]; details?: string[] }) {
  const reduced = useReducedMotion();
  return <figure className="q1-cords">
    <div className="q1-cord-scroll" tabIndex={0} role="region" aria-label="Cantidades y categorías; desplázate horizontalmente si no caben todas">
      <div className="q1-cord-grid" style={{ gridTemplateColumns: `repeat(${values.length}, minmax(135px, 1fr))`, minWidth: `${values.length * 150}px` }}>
        <div className="q1-primary-rope" aria-hidden="true"/>
        {values.map((value,i) => <div className="q1-cord-column" key={i}>
          <svg viewBox="0 0 110 155" role="img" aria-label={`${labels[i]}: ${n(value)}, ${n(value/factor)} por ${n(factor)}`}>
            <motion.g initial={false} animate={{ x:55 }} transition={{ duration:reduced ? 0 : .35 }}>
              <CordStroke d="M0 18C-3 42 4 61 0 79" stroke={i%2 ? '#9b4930' : '#718263'}/>
              <text y="105" textAnchor="middle" className="q1-cord-value">{n(value)}</text>
              <text y="131" textAnchor="middle" className="q1-cord-factor">{n(value/factor)} × {n(factor)}</text>
            </motion.g>
          </svg>
          <strong className="q1-category-name">{labels[i]}</strong>
          {details && <p className="q1-category-detail">{details[i]}</p>}
        </div>)}
      </div>
    </div>
    <figcaption>Funciones según la lectura histórica del modelo. Colores, longitudes y trazos ilustrativos; no reconstruyen las cuerdas ni los nudos del objeto.</figcaption>
  </figure>;
}

function ModelClues() {
  const [part,setPart] = useState(0), [scale,setScale] = useState(0);
  const parts = [
    { label:'Parejas estatales', values:[400,400,150,150,200,200], factor:50, labels:stateServiceLabels, text:'Tres parejas iguales, cada una con una magnitud distinta. La pista es cómo se relacionan las cantidades, no que todos los quipus tengan 400 o 150.' },
    { label:'Relaciones locales', values:[40,40,40,60], factor:20, labels:['Maíz','Ají','Sal','Coca'], text:'En los productores del modelo, tres servicios tienen la misma cantidad y otro una mayor. Probamos tanto la razón exacta 1 : 1 : 1 : 1,5 como la propiedad más general de «tres iguales y uno mayor».' },
    { label:'Pareja de cierre', values:[500,500], factor:500, labels:['Servicio militar','Sustento local'], text:'Al final, 500 y 500 forman otra pareja. Buscamos extremos con cantidades semejantes, sin exigir 500 ni atribuirles automáticamente esas funciones.' },
  ];
  const p = parts[part], multiplier = [1,.5,2][scale];
  return <div className="exhibit q1-model">
    <Choices items={parts.map(p=>p.label)} value={part} onChange={setPart} label="Elegir una pista de Huánuco"/>
    <p aria-live="polite">{p.text}</p>
    <Cords values={p.values.map(v=>v*multiplier)} factor={p.factor*multiplier} labels={p.labels} details={part===0 ? stateServiceDetails : undefined}/>
    <div className="q1-scale"><span>¿Y si otra población usaba otra escala?</span><Choices items={['Modelo','Ejemplo: mitad','Ejemplo: doble']} value={scale} onChange={setScale} label="Cambiar la escala de la ilustración"/></div>
    <p className="q1-equation">{p.values.map(v=>n(v*multiplier)).join(' + ')} = <strong>{n(p.values.reduce((a,b)=>a+b,0)*multiplier)}</strong></p>
    {scale > 0 && <p className="caption">Ejemplo inventado al cambiar la escala. El modelo documentado se ve en «Modelo»; este control no ejecuta un análisis.</p>}
  </div>;
}

const categories = [
  { name:'Extractores', pattern:'extractores_2_1_repetido', values:[120,60,120,60], factor:60, labels:['Oro','Plata','Plumas','Miel'], clue:'Dos parejas repiten la relación del doble: 2 : 1 y 2 : 1.' },
  { name:'Tejedores', pattern:'tejedores_10_1', values:[400,40], factor:40, labels:['Tejedores','Tintoreros'], clue:'Una cantidad es diez veces la otra. Buscamos 10 : 1 a cualquier escala.' },
  { name:'Productores', pattern:'productores_tres_iguales_uno_mayor', values:[40,40,40,60], factor:20, labels:['Maíz','Ají','Sal','Coca'], clue:'Tres iguales y una mayor: una característica compartida, aunque la cuarta no sea exactamente una vez y media.' },
  { name:'Artesanos', pattern:'artesanos_tres_iguales', values:[40,40,40], factor:40, labels:['Calzado','Carpintería','Alfarería'], clue:'Tres cantidades iguales consecutivas. Reconocer la forma no identifica sus oficios.' },
  { name:'Tres parejas', pattern:'estatal_tres_pares', values:[400,400,150,150,200,200], factor:50, labels:stateServiceLabels, clue:'La parte estatal del modelo sugiere tres parejas consecutivas, iguales dentro de cada pareja y de magnitudes distintas entre parejas. En otras piezas buscamos esa forma sin asignarles estas funciones.' },
  { name:'Pareja extrema', pattern:'pareja_extremo', values:[500,500], factor:500, labels:['Servicio militar','Sustento local'], clue:'El cierre del modelo sugiere una pareja semejante en un extremo. La búsqueda admite ambos sentidos, sin exigir 500. Una pareja interior no sustituye un extremo desconocido.' },
];
export function CategorySearch({ data, journey }: { data: Evidence; journey: JourneyData | null }) {
  const [category,setCategory]=useState(1),[tolerance,setTolerance]=useState(0);
  const c=categories[category], row=data.categories.find(r=>r.pattern===c.pattern)!;
  const count=Number(row[['exact','within10','within20'][tolerance]]);
  const examples=data.examples.filter(r=>r.pattern===c.pattern && Number(r.error)<=[1e-12,.10+1e-12,.20+1e-12][tolerance]);
  return <>
    <div className="exhibit">
      <Choices items={categories.map(c=>c.name)} value={category} onChange={setCategory} label="Explorar categorías de la referencia"/>
      <p>{c.clue}</p><Cords values={c.values} factor={c.factor} labels={c.labels} details={c.pattern==='estatal_tres_pares' ? stateServiceDetails : undefined}/>
      <Choices items={['Relación exacta','Hasta 10 % de error','Hasta 20 % de error']} value={tolerance} onChange={setTolerance} label="Elegir tolerancia descriptiva"/>
      <CategoryErrorHelp pattern={c.pattern} tolerance={tolerance}/>
      <div className="q1-count" aria-live="polite"><strong>{count}</strong><div><span>piezas con al menos una coincidencia</span><small>Entre {n(row.evaluable_q)} piezas con una ventana evaluable para esta relación.</small></div></div>
      <div className="q1-count-track" role="img" aria-label={`${count} de ${row.evaluable_q} piezas evaluables`}><span style={{width:`${count/Number(row.evaluable_q)*100}%`}}/></div>
      <p className="caption">Búsqueda ampliada sobre partes conocidas de 576 fichas, resumida por pieza distinta. Las tolerancias conservan la métrica de cada motivo; no son probabilidades de acierto ni nuevos resultados de significación.</p>
      {examples.length>0 && <details><summary>Ver ejemplos y dónde aparece la relación</summary><div className="q1-example-list">{examples.map(r=><p key={r.q}><strong>{r.q}</strong> · cuerdas {r.first}–{r.last} · error {pct(r.error)}{Number(r.n_tied)>1?` · ${r.n_tied} casos empatan en ese error`:''}</p>)}</div><p className="caption">Se muestran hasta tres ejemplos del catálogo. Pueden ser fragmentos de un grupo; no se etiquetan como una categoría histórica completa.</p></details>}
    </div>
    <CategoryValidationHelp rows={journey?.bootcamp}/>
    <Takeaway title="Conservar una pista también significa decir cuándo no alcanza.">Un valor aislado no permite reconocer a los cazadores. La relación pastoral se explora solo como vínculo padre–hija, porque la hija de ajuste no está registrada en esa categoría del CSV del modelo. No fabricamos una lista de oficios a partir de números sueltos.</Takeaway>
  </>;
}

export function BlockSearch({ data }: { data: Evidence }) {
  const [selected,setSelected]=useState(0),[control,setControl]=useState(0);
  const q=['QU0168','QU0120','QU0184'][selected];
  const row=selected===2?data.sensitivity[0]:data.blocks.find(r=>r.q===q);
  if(!row)return <Unavailable error="No está disponible el testigo de este reparto."/>;
  const a=Number(row.left),b=Number(row.right),budget=Number(row.budget_left);
  const p=selected===2?null:Number(row[control?'p_holm_candidates_groups':'p_holm_candidates_cords']);
  const separator=data.separators.find(r=>r.q===q);
  return <div className="exhibit q1-blocks">
    <Choices items={['QU0168 · dos miles','QU0120 · cerca de cuatro mil','QU0184 · parecido menos exacto']} value={selected} onChange={setSelected} label="Comparar testigos de reparto"/>
    <div className="q1-case-heading"><span className="mono">{selected===2?'SENSIBILIDAD · BALANCE HASTA 20 %':'BÚSQUEDA PRINCIPAL · BALANCE HASTA 10 %'}</span><h3>{selected===0?'Dos bloques distintos. La misma suma.':selected===1?'Las sumas difieren. El reparto sigue siendo sencillo.':'Una frontera menos rígida conserva otra pista.'}</h3></div>
    <div className="q1-block-pair" aria-label={`Sumas documentadas de ${q}`}>
      {[a,b].map((v,i)=><div key={i}><span>Bloque {i?'B':'A'} · cuerdas {i?row.cut:row.first}–{i?row.last:row.left_last}</span><strong>{n(v)}</strong><div className="q1-sum-bar"><span style={{width:`${v/Math.max(a,b)*100}%`}}/></div></div>)}
    </div>
    <p className="q1-equation">Suma observada: <strong>{n(a)} + {n(b)} = {n(a+b)}</strong></p>
    <div className="q1-budget"><div><span>Referencia tentativa</span><strong>{n(budget)}{row.reference==='por_bloque'?' por bloque':' compartidos'}</strong></div><div><span>Paso de porcentaje</span><strong>{n(row.grid_percent)} % = {n(budget*Number(row.grid_percent)/100)} unidades</strong></div></div>
    <p>{selected===0?<>Las ocho cantidades encajan en pasos de 1 % de 1 000. No tienen que repetir los porcentajes de Huánuco: comparten la propiedad de un reparto sencillo.</>:selected===1?<>29 de 31 cantidades caen exactamente en pasos de 10 sobre una referencia de 4 000. Las cuentas suman 3 924: no añadimos las 76 unidades que faltan para llegar a la referencia.</>:<>Los bloques difieren un 15,06 %. Si conservamos solo el corte de 10 %, este caso queda fuera; al explorar hasta 20 %, conserva un reparto sencillo. Se muestra con esa condición, sin heredar las pruebas de la búsqueda principal.</>}</p>
    {selected!==2 && <div className="q1-control">
      <Choices items={['Mezclar cantidades','Mover grupos completos']} value={control} onChange={setControl} label="Cambiar el control de la búsqueda de reparto"/>
      <p aria-live="polite"><strong>{selected===0&&!control?'La pista resiste este control.':'Este control no da respaldo corregido al caso.'}</strong> {control?'Al conservar las cantidades juntas en sus grupos, el parecido no supera la corrección.':'Volvemos a elegir tramos, referencias y porcentajes después de mezclar; no comparamos solo con un tramo elegido a favor.'}</p>
      <details><summary>Qué se puso a prueba</summary><p>39 999 réplicas por pieza y por control; búsqueda de todos los tramos entre grupos completos y 18 variantes de referencia/rejilla. p ajustada Holm de la familia numérica, entre 288 pruebas: {p?.toLocaleString('es',{maximumFractionDigits:5})}. No es una probabilidad de que el quipu sea estatal o local.</p></details>
    </div>}
    <div className="q1-local-limit"><Search size={20}/><p>{selected===0?'El reparto está en las cuerdas 1–8; el parecido de seis magnitudes detectado en otra parte de QU0168 no está dentro de ese tramo.':selected===1?'Hay un trío en 239–241 y un perfil de seis magnitudes en 223–241, pero ese perfil atraviesa el corte entre A y B. No demuestra seis categorías locales en B.':'Este caso amplía el catálogo descriptivo. Todavía necesita una prueba que repita también esta elección de tolerancia.'}</p></div>
    {separator && <details><summary>¿Los huecos y la pareja final confirman una división estatal/local?</summary><p>No. El hueco A/B mide {n(separator.gap_AB_cm)} cm; la combinación de jerarquía espacial, cierre y adyacencia no se cumple. {selected===1?'El cierre de QU0120 no es evaluable.':'La pareja final de QU0168 no es semejante y queda fuera del tramo.'} El color está registrado, pero tampoco identifica por sí solo funciones administrativas.</p></details>}
  </div>;
}

export function Neighbors({data}: {data:Evidence}) {
  const [view,setView]=useState(0),[reference,setReference]=useState(0);
  const views=['combinada','numerica','color','jerarquia'];
  const rows=data.neighbors.filter(r=>r.query===(reference?'MODELO_csv26':'MODELO_base23')&&r.view===views[view]);
  return <div className="exhibit q1-neighbors"><Choices items={['Varias familias juntas','Relaciones numéricas','Color','Jerarquía de cuerdas']} value={view} onChange={setView} label="Elegir qué características comparar con el modelo"/>
    <p>Buscamos vecinos entre 571 piezas. Si cambiamos la pregunta, puede cambiar la lista. Una semejanza de color no equivale a una semejanza en las cuentas.</p>
    <div className="evidence-table-wrap"><table className="evidence-table"><caption>Vecinos de {reference?'la versión digital ampliada':'los 23 servicios de referencia'} · menor distancia = mayor parecido observado</caption><thead><tr><th>Pieza</th><th>Distancia</th><th>Qué podemos comparar</th></tr></thead><tbody>{rows.map(r=><tr key={r.q}><td><strong>{r.q}</strong></td><td>{Number(r.distance).toLocaleString('es',{maximumFractionDigits:3})}</td><td>{r.shared_features} rasgos de {r.shared_families} familias{Number(r.n_tied)>1?` · ${r.n_tied} empates`:''}</td></tr>)}</tbody></table></div>
    {!rows.length&&<p role="status">No hay vecinos con cobertura suficiente en esta familia. Desconocido no significa distinto.</p>}
    <p className="caption">Distancia descriptiva de diferencias por familia sobre rasgos compartidos; no es porcentaje de error ni probabilidad. Las listas pueden comparar coberturas diferentes. Esta selección no reemplaza el Top 5 investigado para la pregunta 2.</p>
    <details><summary>¿Cambia el resultado al usar otra versión del modelo?</summary><p>Los 23 servicios suman 3 880. El registro digital ampliado tiene 26 cuerdas principales y suma 4 028. No añadimos valores para llegar al ideal de 4 000 ni tratamos el espaciado dibujado del modelo como una medición.</p><Choices items={['23 servicios de referencia','26 cuerdas del registro digital']} value={reference} onChange={setReference} label="Elegir versión de referencia para los vecinos"/></details>
  </div>;
}

function Verdicts() {
  const [selected,setSelected]=useState(0);
  const cases=[
    {q:'QU0168',label:'Reparto localizado',finding:'Dos bloques de 1 000 y 1 000 con porcentajes sencillos; además aparece en el grupo de 22 piezas.',status:'Respaldo parcial',limit:'La prueba resiste mezclar cantidades, pero no el control que conserva grupos. Los otros motivos no están dentro de esas ocho cuerdas; huecos y cierre no confirman una arquitectura estatal/local.'},
    {q:'QU0120',label:'Reparto y motivos',finding:'Bloques de 1 892 y 2 032; 29 de 31 cantidades en una rejilla sencilla. Hay un trío y un perfil de seis magnitudes en la unión.',status:'Candidato descriptivo',limit:'No supera la corrección individual de esta búsqueda. El perfil atraviesa el corte A/B y el cierre no es evaluable. Se conserva el caso sin presentarlo como una firma validada.'},
    {q:'QU0184',label:'Pistas que se encuentran',finding:'Aparece entre los vecinos combinados del modelo y en el grupo de 22. Con balance hasta 20 %, conserva un reparto de 4 140 y 3 560.',status:'Convergencia descriptiva',limit:'El reparto usa una tolerancia más amplia que la prueba principal. Las distintas apariciones comparten datos y no son confirmaciones independientes.'},
    {q:'QU0151',label:'Una nueva prioridad',finding:'Es el vecino combinado más cercano a la referencia de 23 servicios, sobre ocho rasgos de cuatro familias.',status:'Prioridad de inspección',limit:'La distancia compara solo lo conocido. No demuestra la arquitectura completa, no asigna función histórica y no convierte esta lista en un Top 5 validado.'},
  ];
  const c=cases[selected];
  return <div className="exhibit q1-verdicts"><Choices items={cases.map(c=>c.q)} value={selected} onChange={setSelected} label="Leer el alcance de cada candidato"/><div className="q1-verdict-title"><span className="mono">{c.label}</span><h3>{c.q}</h3><span className="q1-status">{c.status}</span></div><div className="q1-verdict-finding"><Check size={21}/><p>{c.finding}</p></div><div className="q1-verdict-limit"><Minus size={21}/><p>{c.limit}</p></div></div>;
}

export function QuestionOneAnswer({data}:{data:Evidence|null}) {
  const neighbors=data?.neighbors.filter(r=>r.query==='MODELO_base23'&&r.view==='combinada').sort((a,b)=>Number(a.rank)-Number(b.rank));
  return <div className="q1-direct-answer"><h3>Sí: identificamos compatibilidades parciales en piezas concretas.</h3><ol>
    <li><strong>QU0168 y QU0120 comparten una forma de repartir.</strong> QU0168 contiene dos bloques de 1 000 y 1 000; QU0120, de 1 892 y 2 032. Sus partes encajan en pasos porcentuales sencillos. QU0168 tiene respaldo al mezclar cantidades, pero no al mover grupos; QU0120 permanece como candidato descriptivo.</li>
    <li><strong>QU0184 conecta varias búsquedas.</strong> Es vecino del modelo, pertenece al grupo de 22 piezas y conserva un reparto de 4 140 y 3 560 con tolerancia de balance del 20 %. Esa convergencia es descriptiva y comparte datos; no son tres confirmaciones independientes.</li>
    <li><strong>{neighbors?.length?neighbors.map(r=>r.q).join(', '):'Los vecinos combinados'} se acercan al perfil del modelo.</strong> {neighbors?.length?`${neighbors[0].q} encabeza la comparación con los 23 servicios de referencia. `:''}La vecindad combina las características observadas por familias, incluidas las numéricas y cromáticas; cambia según la información disponible y no es un nuevo Top 5 validado.</li>
  </ol><p><strong>El alcance de la respuesta:</strong> encontramos rasgos y relaciones compatibles, no una pieza que valide toda la arquitectura de Huánuco. El color y los huecos no han confirmado la misma división estatal/local; tampoco identificamos los oficios de las cuerdas arqueológicas. Por eso publicamos cada candidato con su evidencia y sus límites.</p></div>;
}

export default function QuestionOne({journey}: {journey:JourneyData|null}) {
  const { data, error } = useSimilarityEvidence();
  const waiting=<Unavailable error={error}/>;
  return <div className="question-one">
    <div className="q1-official-question"><span className="mono">PREGUNTA 1 · BASES DE LA HACKATÓN</span><p>¿Qué quipus del corpus presentan patrones estructurales, numéricos y cromáticos compatibles con el modelo etnohistórico?</p><div><span>Reconocer relaciones</span><ArrowRight size={14}/><span>Buscar semejanzas</span><ArrowRight size={14}/><span>Delimitar lo encontrado</span></div></div>
    <StorySection chapter={chapter} index={0} title="La pista era una manera de organizar las cuentas." question="En Huánuco, una lectura histórica relaciona cantidades con servicios al Inca. Vimos parejas, proporciones y grupos de actividades. ¿Podrían reaparecer esas relaciones aunque cambiaran los números?" source={['BOOTCAMP','COBERTURA']}>
      <p className="body-copy">Un modelo etnohistórico conecta testimonios escritos con una propuesta de cómo se organizaban las cuentas. Aquí partimos de los servicios de Huánuco registrados en 1549 y de su reconstrucción moderna como quipu. La usamos para formular relaciones comprobables; los colores o funciones propuestos no se trasladan automáticamente a otras piezas.</p>
      <ModelClues/><Takeaway title="Compatibilidad: compartir características, no copiar el ejemplo.">Buscamos relaciones numéricas, organización entre grupos y señales del color. Una coincidencia en una dimensión abre una pista; no traduce la pieza ni demuestra que toda su organización sea la de Huánuco.</Takeaway>
    </StorySection>
    <StorySection chapter={chapter} index={1} title="Una pieza incompleta podía conservar una relación legible." question="Para reconocer un trío necesitamos tres cantidades vecinas conocidas. No hace falta que todo el quipu esté intacto. Revisamos qué podíamos comparar en cada pieza, característica por característica." source={['PARCIALES','H-016','H-001']}>
      {data ? <CoverageChart data={data}/> : waiting}
      <Takeaway title="Cada pista conserva su propia oportunidad de comparación.">Una rotura puede impedir comprobar una suma y dejar intacto un patrón de color. Aprovechamos lo que sí podemos observar, sin rellenar huecos con ceros ni confundir un dato ausente con una relación que no aparece. Con esa cobertura definida, buscamos las formas del modelo por separado.</Takeaway>
      <details className="method-note"><summary>Por qué no usamos el parecido global como firma de Huánuco</summary><p>Una búsqueda inicial encontró 52 fichas con un tramo parecido al perfil de seis magnitudes de Huánuco. Una referencia simplemente decreciente encontró 61 con la misma búsqueda. Por eso conservamos ese parecido como pista exploratoria, sin tratarlo como una firma exclusiva del modelo.</p><p className="caption">Resultado histórico de H-001, con su propio universo. Las listas pueden solaparse y no se suman ni se mezclan con los 576 perfiles posteriores. La revisión del orden de magnitudes tampoco identifica por sí sola seis categorías históricas.</p></details>
    </StorySection>
    <StorySection chapter={chapter} index={2} title="Cada parte del modelo nos dio una búsqueda distinta." question="No había que pedir a una sola pieza que se pareciera en todo. Probamos las relaciones de cada categoría por separado, a distintas escalas y con tolerancias visibles." source={['SIMILARES','H-016','PARCIALES']}>
      {data?<><CategoryOverview data={data}/><CategorySearch data={data} journey={journey}/><AuditedRelations journey={journey}/></>:waiting}
    </StorySection>
    <StorySection chapter={chapter} index={3} title="Después buscamos una forma de repartir, no los mismos porcentajes." question="Dos partes podían sumar cantidades grandes y parecidas, con divisiones sencillas sobre una referencia de millares. Ampliamos la búsqueda a todos los tramos entre grupos completos, sin exigir que repitieran las tasas de Huánuco." source={['REPARTOS','SEPARADORES']}>
      {data?<><BlockSearch data={data}/><RepartitionAudit data={data}/></>:waiting}<Takeaway title="A y B son tramos observados. «Estatal» y «local» siguen siendo una hipótesis.">Las sumas parecidas permiten describir un reparto. Para sostener una división administrativa necesitamos más: motivos en el mismo tramo, separaciones físicas, color y cierre coherentes. Una pista ausente o contraria limita esa interpretación, sin borrar la aritmética encontrada.</Takeaway>
    </StorySection>
    <StorySection chapter={chapter} index={4} title="¿Y si el corpus tenía sus propias familias de parecido?" question="Hasta aquí buscábamos características del modelo. Ahora agrupamos piezas por sus rasgos compartidos, sin usar a Huánuco para decidir los grupos. Después volvimos a mirar dónde quedaban los candidatos." source={['SIMILARES','PARCIALES']}>
      {data?<><VectorStructure data={data}/><ClusterMap data={data}/></>:waiting}
    </StorySection>
    <StorySection chapter={chapter} index={5} title="La imagen tenía que resistir más que una mirada." question="Una nube de puntos puede parecer convincente aunque cambie al retirar información o al reorganizar los mismos rasgos. Comparamos métodos, números de grupos, controles y submuestras." source={['SIMILARES']}>
      {data?<ClusterDiagnostics data={data}/>:waiting}
    </StorySection>
    <StorySection chapter={chapter} index={6} title="Volvimos al modelo con más de una forma de mirar." question="Ser vecino por números, por color o por jerarquía no significa lo mismo. La comparación por familias permite ver qué sostiene cada parecido y cuánto queda fuera por falta de información." source={['SIMILARES','COBERTURA']}>
      {data?<Neighbors data={data}/>:waiting}<Takeaway title="El color aporta una dimensión; todavía no nos da un diccionario.">Registramos cambios, alternancias y colores compuestos. Las pruebas anteriores no confirmaron la complementariedad cromática propuesta como regla general. Por eso un vecino cromático es un perfil semejante, no evidencia de que un color nombre el mismo servicio.</Takeaway>
    </StorySection>
    <StorySection chapter={chapter} index={7} title="Seguimos las piezas que conectaban unas búsquedas con otras." question="Ahora podemos cruzar el reparto localizado, la pertenencia a grupos y la cercanía al modelo. También mirar qué pasa con los cinco candidatos que ya habíamos priorizado. Cada columna responde una pregunta diferente." source={['REPARTOS','SIMILARES','H-003']}>
      {data?<CandidateLedger data={data}/>:waiting}
    </StorySection>
    <StorySection chapter={chapter} index={8} title="Del testimonio a la hipótesis: ¿qué balance dejó cada prueba?" question="La tabla de la presentación histórica conecta patrones con documentos y con la reconstrucción moderna. La actualizamos con los hallazgos vigentes: una fuente puede inspirar la búsqueda, pero la evidencia arqueológica y sus controles deciden qué podemos sostener." source={['BOOTCAMP','H-016','COBERTURA','SIMILARES','REPARTOS']}>
      <EthnoHypotheses journey={journey} data={data}/>
    </StorySection>
    <StorySection chapter={chapter} index={9} title="¿Qué quipus son compatibles con Huánuco y en qué sentido?" question="La respuesta distingue repartos localizados, convergencias de pistas y vecinos por perfil. Esas son compatibilidades parciales observables; atribuirles la misma función histórica requiere evidencia adicional." source={['REPARTOS','SIMILARES','H-016','COBERTURA']}>
      <QuestionOneAnswer data={data}/>
      <details className="method-note"><summary>Revisar la evidencia y los límites de cada candidato</summary><Verdicts/></details>
      <a className="q1-return" href="#pregunta-2" onClick={()=>window.scrollTo({top:0,behavior:'instant'})}>La siguiente pregunta: ¿qué cinco piezas priorizar y por qué?<ArrowRight size={18}/></a>
    </StorySection>
  </div>;
}

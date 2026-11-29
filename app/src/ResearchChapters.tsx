import { useState } from 'react';
import { ArrowDown, Check, ChevronRight, GitBranch, Plus } from 'lucide-react';
import { fmt } from './components';
import { Bars, Choices, Stat, StorySection, Takeaway, Unavailable } from './Story';
import type { JourneyData } from './journey';

export default function ResearchChapters({ chapter, data, error }: { chapter: string; data: JourneyData | null; error: string }) {
  switch (chapter) {
    case 'auditoria': return <Audit data={data} error={error}/>;
    case 'candidatos': return <Candidates data={data} error={error}/>;
    case 'cuentas': return <Accounts/>;
    case 'corpus': return <Corpus/>;
    case 'contrastes': return <Contrasts/>;
    case 'redes': return <Networks/>;
    case 'revalidacion': return <Revalidation/>;
    default: return null;
  }
}

const categoryNames: Record<string, string> = { fragmentario_escaso:'Fragmentarios o con pocos datos', protocolo_multibloque:'Protocolos de varios bloques', seriado_cromatico:'Series de color repetidas', tally_plano:'Conteos de cantidades pequeñas', sumacion:'Estructuras de sumación', no_seriado_plano:'Un solo bloque, sin serie' };
const artifactStories: Record<string, [string, string]> = {
  QU0568: ['Todas sus cantidades parecían múltiplos de diez, con varias cuerdas hijas pequeñas.', 'La pieza tiene 25 de 40 cuerdas rotas. La nota del registro advierte que no se pueden leer con seguridad los valores.'],
  QU0386: ['Las cantidades grandes y redondas parecían compatibles con cuotas.', 'Hay 14 de 17 cuerdas rotas y faltan los tipos de nudo que permiten leer las unidades. La pérdida del extremo puede fabricar una apariencia de cantidades redondas.'],
  QU0377: ['Muchas cantidades redondas y una aparente separación de seis centímetros.', 'La auditoría encontró 46 de 51 cuerdas rotas. El hueco físico entre los grupos es de 1,5 cm, no los seis que sugería el campo resumido.'],
  QU0136: ['Cantidades redondas, cuerdas hijas pequeñas y una separación registrada de nueve centímetros.', 'Diecinueve de las 23 cuerdas están rotas. No podíamos interpretar la ausencia de unidades como una elección administrativa.'],
  QU0376: ['Cantidades redondas y un aparente hueco de 7,5 centímetros.', 'Quince de las 24 cuerdas están rotas. Las notas documentan un corte; el hueco real entre los grupos es de un centímetro.'],
  QU0420: ['Muchas cantidades terminaban en cero.', 'El propio registro advierte que el algoritmo de lectura pudo añadir un cero extra. El valor resumido necesitaba esa advertencia para poder interpretarse.'],
  QU0112: ['Todas las cantidades registradas terminaban en cero.', 'La comparación con la lectura de Ascher encontró un desplazamiento decimal por diez. No era una evidencia independiente de cuotas.'],
  QU0113: ['Casi todas las cantidades parecían redondas, junto con una separación grande.', 'El catalogador había interpretado como decenas un único conjunto de nudos simples. Esa decisión de lectura no podía usarse después como prueba de planificación.'],
  QU0434: ['Casi todas las cantidades parecían múltiplos de diez, aunque la mayoría de las cuerdas estaban intactas.', 'Ciento veintiocho de 129 nudos son de un tipo que vale uno. Se habían recodificado según su altura como potencias de diez: el problema era de lectura, no solo de rotura.'],
};
function Audit({ data, error }: { data: JourneyData | null; error: string }) {
  const [artifact, setArtifact] = useState(0);
  const [reveal, setReveal] = useState(false);
  const record = data?.artifacts[artifact];
  return <>
    <StorySection chapter="auditoria" index={0} title="No todas las piezas respondían a la misma pregunta." question="Clasificamos las 587 fichas con cuerdas de primer nivel antes de buscar protocolos parecidos al modelo." source={['H-002']}>
      {data ? <div className="result-panel"><div><Stat value="208 / 587" label="fichas con estructura de varios bloques"/><p>Esta era la categoría de trabajo comparable con el modelo. Las demás conservan su valor: responden a otras preguntas o no tienen datos suficientes para esta búsqueda.</p></div><Bars unit="Fichas por categoría · clasificación en cascada" max={250} rows={data.taxonomy.map(row => ({label:categoryNames[row.arquetipo] || row.arquetipo,value:Number(row.fichas_n),accent:row.arquetipo==='protocolo_multibloque'}))}/></div> : <Unavailable error={error}/>}
      <Takeaway title="Comparar lo comparable.">Separar series, conteos y fragmentos evitaba que una sola medida de parecido mezclara estructuras muy distintas. Estos 208 registros aún necesitaban una revisión de integridad.</Takeaway>
    </StorySection>
    <StorySection chapter="auditoria" index={1} title="Una señal prometedora podía venir de un daño." question="Las cantidades redondas parecían sugerir cuotas. En la edición Large pudimos revisar terminaciones, notas y tipos de nudo." source={['H-002']}>
      {data && record ? <div className="exhibit"><h3>Abre una de las nueve alertas</h3><Choices items={data.artifacts.map(row=>row.quipu_id)} value={artifact} onChange={n=>{setArtifact(n);setReveal(false);}} label="Piezas con artefactos documentados"/><div className="audit-record"><span className="eyebrow mono">{record.quipu_id} · {record.alias}</span><h3>A primera vista</h3><p>{artifactStories[record.quipu_id][0]}</p><button className="primary" onClick={()=>setReveal(v=>!v)}>{reveal ? 'Volver a la señal resumida' : 'Abrir la auditoría física'}<ChevronRight size={18}/></button>{reveal && <div className="revealed-evidence" aria-live="polite"><h3>Lo que encontró la revisión</h3><p>{artifactStories[record.quipu_id][1]}</p>{Number(record.pct_rotas_large)>0 && <Stat value={`${record.pct_rotas_large} %`} label="de cuerdas rotas según la auditoría"/>}<details><summary>Ver la anotación de la tabla de evidencia</summary><p>{record.causa_descarte_large}</p></details></div>}</div></div> : <Unavailable error={error}/>}
      <Takeaway title="El dato resumido no cuenta toda la historia." kind="limit">Si se pierde el extremo de una cuerda, pueden perderse los nudos de unidades. Una abundancia de múltiplos de diez no demuestra por sí sola planificación.</Takeaway>
    </StorySection>
    <StorySection chapter="auditoria" index={2} title="También corregimos lo que significaba una distancia." question="Un campo llamado «espaciado» podía medir el ancho de un grupo, no el hueco que lo separaba del siguiente." source={['H-002', 'H-003']}>
      <SpacingCheck/>
      <Takeaway title="Una medida necesitaba su contexto.">En QU0552, 9,3 cm es el ancho del grupo 6. El hueco entre los grupos 6 y 7 es de 0,5 cm. La revisión evitó convertir el nombre de una columna en evidencia física equivocada.</Takeaway>
    </StorySection>
    <StorySection chapter="auditoria" index={3} title="¿Con qué registros podíamos seguir la búsqueda?" question="Las piezas dañadas y los valores ausentes podían confundir la comparación. Necesitábamos fijar qué registros conservábamos y, dentro de ellos, cuáles tenían información suficiente para cada pregunta." source={['H-016']}>
      <div className="result-panel"><Stat value="331" label="registros conservados para contrastar las relaciones del modelo"/><Stat value="149" label="de esos registros tienen varios bloques de cuerdas"/></div>
      <p className="body-copy">Conservamos registros con al menos 12 cuerdas principales y suficiente información para revisar su estado. Excluimos las nueve alertas y los casos con demasiadas terminaciones rotas o sin información. Lo que no conocemos queda como un dato ausente. También aclaramos una confusión: «sin acabado» no significa «roto», y esas cuerdas se conservan en la comparación.</p>
      <Takeaway title="Cada pregunta necesita sus propios datos.">Para buscar tres cantidades iguales necesitamos tres cuerdas seguidas legibles: 296 registros permiten hacerlo. Para estudiar los extremos quedan 235. La diferencia no es un resultado del patrón: es la información que necesitamos antes de poder buscarlo.</Takeaway>
    </StorySection>
  </>;
}
function SpacingCheck() {
  const [mode,setMode]=useState(0);
  return <div className="exhibit"><Choices items={['Ancho del grupo 6', 'Hueco hasta el grupo 7']} value={mode} onChange={setMode} label="Distinguir dos distancias"/><div className="spacing-illustration" role="img" aria-label="Grupo 6 entre 9,7 y 19 centímetros; grupo 7 empieza en 19,5"><div className={`cluster-span ${!mode?'highlight':''}`}><span>Grupo 6</span><strong>9,7 → 19,0 cm</strong></div><div className={`gap-span ${mode?'highlight':''}`}><span>Hueco</span><strong>0,5 cm</strong></div><div className="next-cluster"><span>Grupo 7</span><strong>19,5 cm →</strong></div></div><p className="caption">Esquema explicativo, sin escala física. Los extremos y las distancias proceden de la auditoría de QU0552.</p><p aria-live="polite">{mode ? 'El siguiente grupo empieza en 19,5 cm: está a 0,5 cm del final del anterior.' : 'El grupo se extiende de 9,7 a 19 cm: ocupa 9,3 cm sobre el cordón.'}</p></div>;
}

const candidateNotes: Record<string, { evidence: string; limit: string }> = {
  QU0552:{evidence:'26 cuerdas principales, cantidades compatibles con tercios y múltiplos de veinte, y un cambio limpio de dirección de nudos entre los tramos 1–17 y 18–26.',limit:'El resultado depende de incluir la dirección de los nudos. No hay un significado probado para sus grupos ni una validación fuera de muestra.'},
  QU0184:{evidence:'Cantidades redondas, una separación física real de 32 cm y una cabecera cercana a la suma de 17 cuerdas hijas del mismo color.',limit:'La dirección de nudos no está registrada. Una de las cabeceras se aproxima al detalle; la otra no cierra de la misma forma.'},
  QU0242:{evidence:'Estructura de varios bloques, cuerdas hijas y nietas, y un vínculo físico documentado con QU0241 y QU0244, en Leymebamba.',limit:'No presenta la misma aritmética de cuotas. Su interés está en la arquitectura y el archivo al que pertenece.'},
  QU0051:{evidence:'Cantidades compatibles con cuotas, una separación real de 6 cm y cuerdas hijas pequeñas respecto a sus padres.',limit:'Aparece en diez de dieciocho configuraciones de la selección; la dirección de nudos no está registrada.'},
  QU0032:{evidence:'Un cambio de dirección de nudos se alinea con un salto de altura, un cambio cromático y una separación física de 15 cm.',limit:'Su presencia en la selección es sensible a las decisiones del detector: aparece en cinco de dieciocho configuraciones.'},
};
function Candidates({ data, error }: { data: JourneyData | null; error: string }) {
  const [index,setIndex]=useState(0);
  const [direction,setDirection]=useState(true);
  const candidates=data?.candidates.filter(row=>row.quipu_id in candidateNotes) || [];
  const row=candidates[index];
  return <>
    <StorySection chapter="candidatos" index={0} title="Buscamos la convergencia de varias pistas." question="Cuotas, separaciones, dirección de nudos, cuerdas hijas y escala: ninguna señal aislada podía decidir la selección." source={['H-003']}>
      {row ? <div className="exhibit"><h3>Los cinco candidatos consolidados</h3><p>Son piezas priorizadas para estudiar, no cinco desciframientos confirmados.</p><Choices items={candidates.map(c=>c.quipu_id)} value={index} onChange={setIndex} label="Elegir candidato"/><div className="candidate-story"><div><span className="eyebrow mono">{row.alias} · {row.procedencia}</span><h3>{row.quipu_id}</h3><p>{candidateNotes[row.quipu_id].evidence}</p></div><Stat value={row.top5_en_18_configs} label="presencias en el Top 5 al variar 18 configuraciones"/></div><Takeaway title="Qué limita este candidato" kind="limit">{candidateNotes[row.quipu_id].limit}</Takeaway></div> : <Unavailable error={error}/>}
    </StorySection>
    <StorySection chapter="candidatos" index={1} title="¿Qué pasaba al quitar una señal?" question="Probamos si la selección dependía de una decisión particular. La dirección de los nudos fue especialmente importante." source={['H-003']}>
      {row ? <div className="exhibit sensitivity-experiment"><label className="switch-control"><input type="checkbox" checked={direction} onChange={e=>setDirection(e.target.checked)}/><span>Incluir la dirección de los nudos en la prueba</span></label><div className="result-panel"><Stat value={`#${direction ? row.rank_con_SZ : row.rank_sin_SZ}`} label={`puesto del detector para ${row.quipu_id}`} note="Este puesto de una configuración concreta no es el orden editorial de los cinco candidatos."/><div className="sensitivity-result" aria-live="polite"><h3>{row.quipu_id==='QU0552' ? direction ? 'La convergencia supera el control de esta prueba.' : 'Sin esa señal, la evidencia deja de ser concluyente.' : 'La sensibilidad también forma parte del resultado.'}</h3><p>{row.quipu_id==='QU0552' ? 'QU0552 pasa del puesto 1 al 2 al quitar la dirección de los nudos. Además, su prueba ajustada deja de superar el umbral de 0,05. Que siga arriba en el ranking no basta para conservar la misma afirmación estadística.' : candidateNotes[row.quipu_id].limit}</p><details><summary>Ver la cifra de la prueba</summary><p>Valor ajustado para esta configuración: {direction ? row.FWER_U2 : row.FWER_sin_SZ}. Evidencia condicional al protocolo explorado, sin prueba semántica ni validación independiente.</p></details></div></div></div> : <Unavailable error={error}/>}
      <Takeaway title="Un ranking no es una certeza." kind="limit">Conservamos las dos lecturas: qué pieza se prioriza y cuánto depende esa prioridad de los datos disponibles. «No registrado» tampoco significa «físicamente ausente».</Takeaway>
    </StorySection>
    <StorySection chapter="candidatos" index={2} title="El objeto aportaba pistas que la suma no mostraba." question="Fuimos a la dirección de los nudos, a la forma de anclar las cuerdas y a sus alturas. No todos esos rasgos dividían las piezas de la misma manera." source={['H-003','H-004']}>
      <DirectionDiagram/>
      <Takeaway title="La construcción era informativa, pero no universal.">Solo cuatro de 153 protocolos limpios reunieron los cambios constructivos y de altura exigidos por esa prueba. No encontramos un divisor administrativo universal en la torsión o la fibra.</Takeaway>
    </StorySection>
  </>;
}
function DirectionDiagram(){
  const [mode,setMode]=useState(0);
  return <div className="exhibit"><h3>QU0552: un cambio en los nudos, no en la torsión</h3><Choices items={['Dirección de nudos','Torsión de cuerda']} value={mode} onChange={setMode} label="Rasgo constructivo"/><div className="direction-strip" role="img" aria-label={mode?'Las 26 cuerdas tienen torsión S':'Las primeras 17 cuerdas tienen nudos S; las nueve restantes, Z'}>{Array.from({length:26},(_,i)=><span className={!mode&&i>=17?'second-direction':''} key={i}>{!mode&&i>=17?'Z':'S'}</span>)}</div><p>{mode?'La torsión permanece en S en las 26 cuerdas. No es la variable que divide estos tramos.':'La dirección de los nudos cambia una sola vez: 17 cuerdas S, seguidas de nueve Z.'}</p><p className="caption">Las letras son códigos de orientación, no categorías que hayamos traducido. Esquema del registro de QU0552.</p></div>;
}

function Accounts(){
  const [header,setHeader]=useState(0);
  const [piece,setPiece]=useState(1);
  return <>
    <StorySection chapter="cuentas" index={0} title="Una cabecera parecía reunir el detalle." question="En QU0184, comparamos las cuerdas de cabecera con los valores del cuerpo y de las cuerdas hijas, separando los colores." source={['H-004']}>
      <div className="exhibit"><h3>QU0184 · Pachacamac</h3><Choices items={['Cabecera marrón','Cabecera blanca']} value={header} onChange={setHeader} label="Cabecera a comprobar"/><Bars unit="Cantidades registradas" rows={header?[{label:'Cabecera blanca',value:14430,accent:true},{label:'Suma de cuerdas principales blancas',value:12327}]:[{label:'Cabecera marrón',value:23500,accent:true},{label:'Suma de 17 cuerdas hijas marrones',value:23204}]} max={25000}/><div className="explore-detail" aria-live="polite"><h3>{header?'Esta cuenta no cerraba de la misma forma.':'Una aproximación del 98,7 %, no una igualdad exacta.'}</h3><p>{header?'La diferencia es de 2 103. No convertimos las dos cabeceras en el mismo mecanismo por analogía.':'La diferencia es de 296. Verificamos la relación numérica; no sabemos si la diferencia representa una pérdida, un ajuste u otra situación histórica.'}</p></div></div>
    </StorySection>
    <StorySection chapter="cuentas" index={1} title="El candidato de Sierra estaba unido a otras piezas." question="Las notas de catálogo registraban un nudo que ataba QU0241, QU0242 y QU0244. Era una relación física real que podíamos seguir." source={['H-004','H-005']}>
      <div className="exhibit"><h3>El trío de Leymebamba</h3><div className="linked-pieces" role="group" aria-label="Piezas físicamente atadas">{['QU0241','QU0242','QU0244'].map((q,i)=><button aria-pressed={piece===i} onClick={()=>setPiece(i)} key={q}><GitBranch size={24}/><strong>{q}</strong><span>{['257C','257D','257F'][i]}</span></button>)}</div><div className="explore-detail" aria-live="polite"><h3>{['QU0241: detalle con varios niveles','QU0242: el candidato que nos llevó al atado','QU0244: un resumen dentro de la pieza'][piece]}</h3><p>{['Tiene cuerdas hijas y nietas. Su total observado incluye valores no registrados: no completamos los huecos para cerrar una cuenta.','Apareció en las 18 configuraciones de sensibilidad del Top 5. Las notas del cordón principal documentan la unión con las otras dos piezas.','Un grupo suma 2 018 y una cuerda posterior registra exactamente 2 018. Otro grupo suma 220 y otra cuerda registra 220. La forma de anclaje distingue detalle y resumen.'][piece]}</p></div><p className="caption">Este diagrama representa un atado físico documentado, no una suma entre los tres quipus.</p></div>
    </StorySection>
    <StorySection chapter="cuentas" index={2} title="Estar juntos no bastaba para sumar sus cuentas." question="Contrastamos las relaciones entre piezas con mil lotes externos comparables y corregimos las 66 pruebas del conjunto." source={['H-005']}>
      <div className="two-findings"><div><span className="status-label">DENTRO DE QU0244</span><h3>Resúmenes comprobados</h3><p>2 018 = 2 018 y 220 = 220. Hay relaciones aritméticas internas verificadas.</p></div><div><span className="status-label">ENTRE LAS PIEZAS DEL LOTE</span><h3>Sin vínculo contable validado</h3><p>Las coincidencias entre quipus no superaron el control conjunto. El atado físico sigue siendo un hecho; la transferencia de cuentas, una hipótesis.</p></div></div>
      <Takeaway title="Aprendimos a separar dos relaciones.">Un archivo puede compartir una historia material sin que hayamos demostrado cómo se conectan sus cantidades. Ese resultado negativo también cambió la búsqueda.</Takeaway>
    </StorySection>
  </>;
}

const balanceRows = [
  [25691,8731,11730,5230],[1068,362,457,249],[42760,14743,18053,9964],[1896,641,808,448],
  [19274,6521,8220,4533],[5485,1862,2330,1293],[6541,2222,2777,1542],[43372,14701,18475,10196],
];
function Corpus(){
  const [deduction,setDeduction]=useState(0);
  const [column,setColumn]=useState(0);
  const [color,setColor]=useState(0);
  const [search,setSearch]=useState(0);
  const selected=balanceRows[column];
  const sum=selected.slice(1).reduce((a,b)=>a+b,0);
  const operations=[[106,15,91],[206,15,191],[238,15,223],[613,10,603],[328,10,318]];
  const operation=operations[deduction];
  const colorRoles=[
    {name:'Blanco al inicio',colors:['#ded6c3','#95734f','#95734f','#95734f'],text:'El blanco sólido aparece favorecido al inicio en el conjunto estudiado. La revisión posterior precisó que esta regla no se replica con la misma fuerza en Leymebamba.'},
    {name:'Compuestos al cierre',colors:['#95734f','#95734f','#95734f','compound'],text:'Los colores compuestos se concentran al cierre. La revisión posterior encontró esta tendencia tanto en Costa como en Leymebamba.'},
    {name:'Moteado en el interior',colors:['#95734f','mottled','mottled','#95734f'],text:'El moteado evita los bordes en el conjunto estudiado. La revisión posterior limitó su generalización: no se replica de igual forma en Leymebamba.'},
  ];
  return <>
    <StorySection chapter="corpus" index={0} title="En Incahuasi se repetía la misma resta." question="Buscamos cantidades enlazadas por una deducción constante, en lugar de exigir las proporciones del modelo." source={['H-006']}>
      <div className="exhibit"><h3>Una operación que reaparece</h3><Choices items={operations.map((_,i)=>`Ejemplo ${i+1}`)} value={deduction} onChange={setDeduction} label="Ejemplos documentados de deducción"/><div className="number-equation" aria-live="polite"><strong>{fmt(operation[0])}</strong><span>−</span><strong className="accent-text">{operation[1]}</strong><span>=</span><strong>{fmt(operation[2])}</strong></div><p>{deduction<3?'QU0488: se repite una deducción de 15.':'QU0489: se repite una deducción de 10.'}</p><div className="result-panel"><Stat value="6 / 29" label="fichas de Incahuasi con el patrón estricto"/><Stat value="0 / 558" label="fichas del resto del corpus con ese mismo patrón"/></div><p className="caption">El criterio exige al menos cuatro tripletas exactas no solapadas. No basta con encontrar una resta aislada.</p></div>
      <Takeaway title="La operación era más informativa que el parecido general.">Había deducciones constantes verificadas en este conjunto. Su relación con prácticas fiscales se interpreta junto con la procedencia y la literatura, no a partir de una sola igualdad.</Takeaway>
    </StorySection>
    <StorySection chapter="corpus" index={1} title="Algunas cuentas se podían comprobar columna a columna." question="En QU0131, ocho cuerdas de resumen corresponden a otros tres grupos de ocho. Probamos la relación en cada posición." source={['H-008']}>
      <div className="exhibit"><h3>QU0131 · Ica</h3><Choices items={balanceRows.map((_,i)=>`Columna ${i+1}`)} value={column} onChange={setColumn} label="Columna de la cuenta"/><div className="account-column" aria-live="polite"><div><span>Valores en los tres grupos de detalle</span><strong>{selected.slice(1).map(fmt).join(' + ')}</strong><span>Suman {fmt(sum)}</span></div><div className="account-connector"><ArrowDown size={24}/></div><div><span>Cuerda del grupo de resumen</span><strong>{fmt(selected[0])}</strong><span>{sum===selected[0]?'Coincidencia exacta':`Diferencia de ${fmt(sum-selected[0])}`}</span></div></div><p>Coinciden exactamente siete de ocho columnas. El resumen total registra 146 087 frente a 146 088 en el detalle: una diferencia de una unidad.</p><p className="caption">Es un libro mayor ya descrito por Ascher y Ascher. Nuestro auditor lo redescubrió y lo distinguió de falsos positivos; no lo presentamos como un descubrimiento histórico nuevo.</p></div>
    </StorySection>
    <StorySection chapter="corpus" index={2} title="El color parecía organizar la lectura." question="En vez de asignar una palabra fija a cada color, medimos dónde aparecían los colores y cómo se relacionaban con la construcción." source={['H-007','H-011']}>
      <div className="exhibit"><h3>¿Apertura, interior o cierre?</h3><Choices items={colorRoles.map(role=>role.name)} value={color} onChange={setColor} label="Funciones cromáticas observadas"/><div className="color-grammar" aria-label="Esquema ilustrativo de posiciones en un grupo"><div className="color-primary"/>{colorRoles[color].colors.map((c,i)=><div key={i} className="color-position"><div className={`color-cord ${c==='compound'?'compound':c==='mottled'?'mottled':''}`} style={c.startsWith('#')?{background:c}:undefined}/><span>{i===0?'Inicio':i===3?'Cierre':'Interior'}</span></div>)}</div><p aria-live="polite">{colorRoles[color].text}</p><p className="caption">Esquema ilustrativo del papel posicional, no reconstrucción de un grupo arqueológico concreto ni regla obligatoria para cada pieza.</p></div>
      <Takeaway title="Una gramática posible, no un diccionario de colores.">La posición y las relaciones resultaban más informativas que «este color siempre significa esta cosa». Las revisiones regionales limitaron cuáles reglas podíamos extender.</Takeaway>
    </StorySection>
    <StorySection chapter="corpus" index={3} title="Las estructuras repetidas fueron más claras que las familias automáticas." question="Probamos tanto agrupamientos sin etiquetas como perfiles proporcionales repetidos dentro de las piezas." source={['H-009']}>
      <div className="exhibit"><Choices items={['Agrupar automáticamente','Buscar plantillas repetidas']} value={search} onChange={setSearch} label="Dos formas de explorar el corpus"/>{search ? <><Stat value="42 / 119" label="fichas evaluables con perfiles proporcionales repetidos"/><p>Los grupos de una misma pieza repetían una distribución posicional. La señal resistió controles que conservaban las cantidades de cada grupo.</p></> : <><h3>El agrupamiento no justificó familias naturales separadas.</h3><p>La mejor partición completa era débil. Una de sus agrupaciones capturaba la ausencia de datos constructivos de un catálogo, en vez de un parentesco demostrado.</p><p>La variación geográfica sí conservó una asociación global tras controlar el museo, pero eso tampoco aislaba escuelas regionales puras.</p></>}</div>
      <Takeaway title="La forma repetida abrió una nueva pregunta.">Si una pieza reutilizaba una plantilla, podíamos investigar qué operación realizaba. Esa anatomía se completó después, junto con las redes entre quipus.</Takeaway>
    </StorySection>
  </>;
}

function Contrasts(){
  const [positive,setPositive]=useState(0);
  const [negative,setNegative]=useState(0);
  const [control,setControl]=useState(0);
  const negatives=[
    ['Razones fijas','Las razones 2:1, 5:1 y 10:1 eran llamativas en el modelo, pero no mostraron un exceso robusto frente a los controles del corpus.'],
    ['Orden local: descarte corregido','Al volver a las categorías del modelo, encontramos que habíamos agrupado mal las últimas cantidades. Corregirlo cambió la conclusión: el orden de las seis sumas sí aparece más de lo esperado. Otra forma que buscábamos, con cantidades mayores en los dos extremos, sigue sin dar una señal. Una corrección no confirma automáticamente las otras hipótesis.'],
    ['El «68 azul»','No encontramos una regla general que hiciera a los ajustes menos redondos o que concentrara las excepciones numéricas en colores raros. Las cuerdas hijas eran, de hecho, más frecuentemente múltiplos de diez que sus padres.'],
  ];
  return <>
    <StorySection chapter="contrastes" index={0} title="Algunas ideas del modelo sí tenían una regularidad más amplia." question="Volvimos a las hipótesis de la presentación y las sometimos a pruebas que conservaban los valores disponibles y sus huecos." source={['H-010']}>
      <div className="exhibit"><Choices items={['Pares iguales a distintas escalas','Cuerdas sin nudos en los bordes']} value={positive} onChange={setPositive} label="Regularidades contrastadas"/>{positive ? <><Bars unit="Porcentaje de cuerdas sin nudos situado en bordes de grupo" rows={[{label:'Observado',value:43.8,accent:true},{label:'Esperado al reordenar',value:36.3}]} max={50}/><p>Las cuerdas intactas sin nudos se concentran más en los bordes de lo esperado. Eso es compatible con un papel delimitador; no autoriza a convertir los valores desconocidos en cero.</p></> : <><Bars unit="Fichas con pares iguales en dos o más escalas numéricas" rows={[{label:'Observadas',value:55,accent:true},{label:'Esperadas en el control',value:29.6}]} max={60}/><p>La duplicación de cantidades adyacentes no era solo un efecto de mezclar números. El resultado global no identifica por sí mismo una actividad tributaria específica.</p></>}</div>
    </StorySection>
    <StorySection chapter="contrastes" index={1} title="Otros detalles no se podían trasladar al corpus." question="Que una relación aparezca en el modelo no implica que sea una regla general de los quipus arqueológicos." source={['H-010']}>
      <div className="exhibit"><Choices items={negatives.map(n=>n[0])} value={negative} onChange={setNegative} label="Hipótesis que no se generalizaron"/><div className="explore-detail" aria-live="polite"><h3>{negatives[negative][0]}</h3><p>{negatives[negative][1]}</p></div></div>
      <Takeaway title="No confirmar no equivale a demostrar que nunca ocurrió." kind="limit">Estas pruebas limitan la afirmación para el corpus y el criterio estudiados. Una coincidencia individual todavía puede ser una pregunta de investigación, pero no una regla validada.</Takeaway>
    </StorySection>
    <StorySection chapter="contrastes" index={2} title="Un patrón podía desaparecer al hacer la comparación correcta." question="La asociación aparente entre paridad y dirección de nudos parecía muy fuerte. La revisamos separando los tipos físicos de nudo." source={['H-011']}>
      <div className="exhibit"><Choices items={['Mezclar los tipos de nudo','Comparar dentro del mismo tipo']} value={control} onChange={setControl} label="Control de la asociación aparente"/><div className="explore-detail" aria-live="polite"><h3>{control?'La asociación deja de sostenerse.':'La mezcla parecía mostrar una asociación.'}</h3><p>{control?'Al mantener fijo el tipo de nudo, no quedan fichas significativas en las pruebas separadas de nudos largos o simples. La relación inicial dependía de cómo se construyen los números.':'El análisis sin separar tipos daba una señal en 27 de 98 quipus. Pero unidades y órdenes superiores no usan los mismos tipos de nudo: esa mezcla podía fabricar una explicación cultural aparente.'}</p></div><p className="caption">Las pruebas separadas tienen distintos universos elegibles: no se trata de restar porcentajes entre muestras idénticas.</p></div>
      <Takeaway title="También limitamos los contrastes regionales.">Los 20 quipus limpios etiquetados como Sierra en esa comparación proceden de Leymebamba. No bastan para convertir una convención local en una ley de toda la Sierra. La concentración de cantidades redondas tampoco prueba por sí sola la función histórica de una pieza.</Takeaway>
    </StorySection>
  </>;
}

function Networks(){
  const [network,setNetwork]=useState(0);
  const [link,setLink]=useState(0);
  const [pair,setPair]=useState(0);
  const [template,setTemplate]=useState(0);
  const pairs=[['QU0048 ↔ QU0346','Lima ↔ Gotemburgo','Dos piezas físicas distintas con largas coincidencias numéricas; la comparación cromática posterior mostró que no eran copias de todos sus colores.'],['QU0094 ↔ QU0571','París ↔ Lima','Comparten valores y diferencias sistemáticas pequeñas. No tratamos una copia auditada como una identidad perfecta.'],['QU0423 ↔ QU0424','Pachacamac','El nuevo par de la ronda 6 también tiene una unión física documentada en las notas del museo.']];
  const templates=[['Sumación o deducción',5,'Un valor se relaciona con los otros mediante una suma o una resta repetida.'],['Matriz con resumen',1,'El caso de QU0131: el resumen corresponde a las columnas del detalle.'],['Cuota fija repetida',5,'Grupos que repiten cantidades a una escala prácticamente constante.'],['Escalamiento proporcional',5,'Grupos que conservan sus proporciones aunque cambie la escala.'],['Perfil posicional jerárquico',26,'Una distribución estable entre posiciones, sin asignar todavía nombres históricos a esas posiciones.']] as const;
  return <>
    <StorySection chapter="redes" index={0} title="Buscamos si el detalle de una pieza reaparecía en otra." question="El detector se calibró contra 4 250 pares y tríos de control de otros sitios, incluidos controles emparejados por tamaño." source={['H-012']}>
      <div className="exhibit"><Choices items={['Puruchuco · control conocido','Incahuasi · segunda cadena']} value={network} onChange={n=>{setNetwork(n);setLink(0);}} label="Red contable a explorar"/><div className="network-tree"><div className="network-node"><span>{network?'Libro de detalle':'Detalle · nivel I'}</span><strong>{network?'QU0502':'QU0287'}</strong></div><ArrowDown size={26}/><div className="network-branches">{(network?['QU0487','QU0499']:['QU0292','QU0288']).map((q,i)=><button className="network-node" key={q} aria-pressed={link===i} onClick={()=>setLink(i)}><span>{network?'Resumen candidato':'Nivel II'}</span><strong>{q}</strong></button>)}</div>{!network&&<><ArrowDown size={26}/><div className="network-node"><span>Consolidado · nivel III</span><strong>QU0291 / QU0290</strong></div></>}</div><div className="explore-detail" aria-live="polite"><h3>{network?(link?'QU0502 → QU0499':'QU0502 → QU0487'):(link?'La ruta por QU0288':'La ruta por QU0292')}</h3><p>{network?(link?'Coinciden 15 de 33 sumas de grupo; siete son exactas. QU0499 presenta además la deducción constante de 47 documentada antes.':'Coinciden 18 de 33 sumas de grupo bajo el criterio de la prueba; once son exactas. Es la segunda cadena identificada en Incahuasi, distinta de la que partía de QU0492.'):(link?'El paso de QU0287 a QU0288 tiene nueve de catorce coincidencias exactas. QU0288 conecta después con los consolidados superiores.':'El paso de QU0287 a QU0292 tiene diez de catorce coincidencias exactas. QU0292 conecta con QU0291 y QU0290 con catorce de catorce columnas exactas en cada relación.')}</p></div><p className="caption">Diagrama de relaciones evaluadas; no representa ubicación física ni demuestra el traslado histórico de objetos. Puruchuco es un redescubrimiento de una red publicada en 2005.</p></div>
      <Takeaway title="No conectamos todos los parecidos.">Los otros archivos evaluados no alcanzaron una jerarquía aditiva multinivel equivalente que superara estos controles. El resultado está delimitado por el detector y el corpus.</Takeaway>
    </StorySection>
    <StorySection chapter="redes" index={1} title="También reunimos cuentas hoy separadas entre colecciones." question="Comprobamos que los pares fueran objetos distintos, no dos fichas del mismo objeto. El catálogo pasó de 21 a 24 pares físicos tras la ronda 6." source={['H-006','H-010','H-012']}>
      <div className="exhibit"><Choices items={pairs.map(p=>p[0])} value={pair} onChange={setPair} label="Pares de piezas"/><div className="explore-detail" aria-live="polite"><span className="eyebrow mono">{pairs[pair][1]}</span><h3>{pairs[pair][0]}</h3><p>{pairs[pair][2]}</p></div><p>En los pares auditados cromáticamente, la coincidencia de color fue de apenas 0–31 %. La continuidad numérica y la continuidad de color eran preguntas distintas.</p></div>
    </StorySection>
    <StorySection chapter="redes" index={2} title="Las 42 plantillas no hacían todas lo mismo." question="Volvimos a los perfiles repetidos de la ronda 5 y distinguimos su operación, en vez de tratarlos como una sola familia." source={['H-009','H-012']}>
      <div className="exhibit"><Choices items={templates.map(t=>t[0])} value={template} onChange={setTemplate} label="Anatomía de las plantillas"/><div className="result-panel"><Stat value={`${templates[template][1]} / 42`} label={templates[template][0]}/><p aria-live="polite">{templates[template][2]}</p></div><p className="caption">Las cinco categorías reúnen 5 + 1 + 5 + 5 + 26 = 42 fichas. Describen la operación observada, sin traducir su contenido histórico.</p></div>
    </StorySection>
  </>;
}

function Revalidation(){
  const [profile,setProfile]=useState(0);
  const [tree,setTree]=useState(0);
  const [reveal,setReveal]=useState(false);
  const [physics,setPhysics]=useState(0);
  const trees=[{parent:8,children:[2,1,1,4],cord:71},{parent:11,children:[1,1,1,2,2,4],cord:74},{parent:54,children:[3,10,1,10,30],cord:152}];
  const branch=trees[tree];
  const physical=[{value:'154 / 184',label:'quipus con cuerdas anudadas más cortas que las intactas sin nudos',effect:'−3,89 cm de diferencia media · incluye cuerdas sin acabado',text:'Es compatible con cuerdas preparadas a una longitud de base y acortadas por el anudado. La medición no demuestra por sí sola una secuencia histórica única de fabricación.'},{value:'93 / 98',label:'quipus con nudos simples de decenas más cerca del cordón que los nudos de unidades',effect:'93 de 98 registros conservan la diferencia de altura',text:'La primera cuenta daba 146 de 153, pero incluía cuerdas rotas y registros que no cumplían el filtro anunciado. Al corregirlo, 93 de 98 conservan la diferencia. Comparamos tipos físicos de nudo: usar una altura para asignar un valor y luego presentar esa misma altura como prueba del valor habría sido circular.'},{value:'24 × 4',label:'canutos por cuatro cuerdas en QU0368, Valle de Pisco',effect:'96 cuerdas envueltas',text:'Es el único quipu curado mapeado en ese inventario de canutos. Es un caso descriptivo documentado, no una frecuencia general del corpus.'}];
  return <>
    <StorySection chapter="revalidacion" index={0} title="Encontramos seis posiciones, pero no eran las seis de Huánuco." question="La frecuencia bruta de «seis» no había sido especial. Otra pregunta fue si grupos completos de seis cuerdas compartían una distribución posicional y un modo de totalizar." source={['H-001','H-013']}>
      <div className="exhibit"><Choices items={['Distribución de Huánuco','Perfil del conjunto M = 6','Cuerdas de resumen adyacentes']} value={profile} onChange={setProfile} label="Revalidación de seis posiciones"/>{profile===2?<><Bars unit="Cuerdas de resumen que igualan exactamente al grupo vecino" rows={[{label:'Observadas',value:46,accent:true},{label:'Esperadas al permutar',value:3.3}]} max={50}/><p>Son 46 de 127 cuerdas superiores adyacentes evaluadas en 23 fichas limpias. De las 46 sumas exactas, 32 corresponden a grupos de seis cuerdas.</p></>:<Bars unit="Distribución porcentual por posición · valores redondeados" max={50} rows={(profile?[6.1,19.4,10.5,45.7,8.9,9.5]:[26.1,31.9,17.4,13,2.9,8.7]).map((value,i)=>({label:`Posición ${i+1}`,value,accent:profile?i===3:i===1}))}/>}<p className="caption">El perfil M = 6 se estudió en 20 fichas con al menos tres grupos completos de seis. La semejanza entre posiciones sobrevivió al control de un solo quipu por museo (13 museos). No es el mismo universo ni la misma prueba de H-001.</p></div>
      <Takeaway title="Una revisión cambió cómo enlazábamos las cuerdas.">Las cuerdas superiores de resumen estaban registradas en su propio grupo, junto al grupo que sumaban. Exigir vecindad física corrigió el emparejamiento inicial. Huánuco no registra esas cuerdas superiores.</Takeaway>
    </StorySection>
    <StorySection chapter="revalidacion" index={1} title="Una cuerda podía desglosarse en hijas de otros colores." question="Ampliamos la búsqueda de sumas padre–hijas y corregimos el hecho de haber examinado 186 fichas elegibles." source={['H-008','H-014']}>
      <div className="exhibit"><h3>QU0333 · Nazca</h3><Choices items={trees.map(t=>`Cuerda ${t.cord}`)} value={tree} onChange={n=>{setTree(n);setReveal(false);}} label="Ejemplos publicados del árbol contable"/><div className="sum-tree"><div className="parent-value"><span>Cuerda padre</span><strong>{branch.parent}</strong></div><ArrowDown size={26}/>{reveal?<><div className="child-values">{branch.children.map((v,i)=><span key={i}>{v}</span>)}</div><p className="sum-result">{branch.children.join(' + ')} = <strong>{branch.parent}</strong></p></>:<button className="primary" onClick={()=>setReveal(true)}><Plus size={18}/>Ver sus cuerdas hijas</button>}</div><p>En QU0333, 16 de 70 padres con varias hijas suman exactamente su desglose. Es el único árbol de varias hijas que supera la corrección de esta prueba.</p><p className="caption">QU0246 y QU0427 se sostienen principalmente como relaciones espejo de una hija, no como árboles equivalentes. El desglose tampoco se generaliza de forma recursiva al siguiente nivel.</p></div>
    </StorySection>
    <StorySection chapter="revalidacion" index={2} title="La materia ofrecía una comprobación independiente." question="La auditoría precisó el alcance de la grilla y comparó políticas de terminación. U significa sin acabado, no roto ni desconocido: se conserva en la sensibilidad mostrada." source={['H-015','H-016']}>
      <div className="exhibit"><Choices items={['Longitud de cuerdas','Altura y tipo de nudo','Canutos de Pisco']} value={physics} onChange={setPhysics} label="Evidencia física revisada"/><div className="result-panel"><Stat value={physical[physics].value} label={physical[physics].label} note={physical[physics].effect}/><p aria-live="polite">{physical[physics].text}</p></div></div>
    </StorySection>
    <StorySection chapter="revalidacion" index={3} title="Conservamos las relaciones y sus límites." question="El resultado del recorrido no es un diccionario descifrado. Es un conjunto de relaciones que se pueden inspeccionar, reproducir y volver a cuestionar." source={['H-013','H-014','H-015']}>
      <div className="conclusion-list"><div><Check size={22}/><p>Hay órdenes, cuentas, plantillas y algunas conexiones entre piezas que superan sus controles documentados.</p></div><div><Check size={22}/><p>Los controles también identificaron roturas, sesgos de catálogo, coincidencias fáciles y afirmaciones demasiado generales.</p></div><div><GitBranch size={22}/><p>El significado histórico de las categorías y una validación independiente fuera del corpus siguen abiertos.</p></div></div>
      <Takeaway title="La evidencia queda abierta a revisión.">Cada capítulo enlaza los hallazgos originales y sus instrucciones de reproducción. Los tamaños de muestra cambian según la pregunta; no los presentamos como si fueran una única prueba.</Takeaway>
    </StorySection>
  </>;
}

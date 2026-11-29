import { stateServiceLabels, stateServiceDetails } from './modelServices';
import { useState } from 'react';
import { Bars, Choices, Sources, Stat, StorySection, Takeaway, Unavailable } from './Story';
import type { JourneyData } from './journey';
import { ControlRange, RelatedTests, ToleranceChart } from './StatisticalCharts';
import Conclusions from './Conclusions';
import { CandidateStability, ModelComparison, PairTolerance, ShuffleIllustration } from './EvidenceExplorations';

type Row = Record<string, string>;
const local = [
  { name: 'Extractores', ratio: [2,1,2,1], values: [120,60,120,60], factor: 60, labels: ['Oro','Plata','Plumas','Miel'], text: 'En el modelo, oro y plata forman una pareja de 120 y 60; plumas y miel repiten esas cantidades. ¿Reaparece esa relación de «el doble» en otros grupos de cuerdas?', family: 'extractores_2_1_repetido' },
  { name: 'Tejedores', ratio: [10,1], values: [400,40], factor: 40, labels: ['Tejedores','Tintoreros'], text: 'El modelo reúne 400 tejedores y 40 tintoreros: diez por cada uno. ¿Podría reconocerse esa relación aunque otro quipu registrara cantidades distintas?', family: 'tejedores_10_1' },
  { name: 'Pastores', ratio: [1], values: [240], factor: 240, labels: ['Cuidado del ganado'], text: 'El modelo menciona 240 pastores y una variante de 40 interpretada como ajuste. Eso invita a buscar una cuerda hija menor que su padre. Hay un límite: el registro digital del modelo no incluye esa hija pastoral, así que la comparación solo explora una posibilidad.', family: 'pastores_proxy_subsidiaria_1_6' },
  { name: 'Productores', ratio: [1,1,1,1.5], values: [40,40,40,60], factor: 40, labels: ['Maíz','Ají','Sal','Coca'], text: 'Tres servicios registran 40 y un cuarto, 60. La pista es una repetición que se rompe al final: tres cantidades iguales y una mayor. ¿Aparece esa forma en otros quipus?', family: 'productores_1_1_1_1_5' },
  { name: 'Cazadores', ratio: [1], values: [40], factor: 40, labels: ['Cacerías'], text: 'Los cazadores aparecen en una sola cantidad. Si aceptamos que cada quipu puede usar otra escala, ese número por sí solo no permite reconocer su actividad. Aquí necesitamos una pista adicional.', family: '' },
  { name: 'Artesanos', ratio: [1,1,1], values: [40,40,40], factor: 40, labels: ['Calzado','Carpintería','Alfarería'], text: 'El modelo asigna 40 a cada uno de tres oficios: calzado, carpintería y alfarería. Podemos buscar tres cantidades iguales juntas. Encontrarlas nos daría una semejanza comprobable; sus oficios seguirían por averiguar.', family: 'artesanos_tres_iguales' },
];
const tolerances = ['0', '0.05', '0.1', '0.2'];

function Motif({ values, scale = 1, labels, factor, details, showTotal = false }: {
  values: number[]; scale?: number; labels?: string[]; details?: string[]; factor?: number; showTotal?: boolean;
}) {
  const max = Math.max(...values);
  const amounts = values.map(v => v * scale);
  const number = (value: number) => Number(value.toFixed(2)).toLocaleString('es');
  return <div className="motif-example">
    <div className="motif-scroll"><div className="motif-diagram" style={{ gridTemplateColumns: `repeat(${values.length}, minmax(90px, 1fr))`, minWidth: `${values.length * (details ? 150 : 106)}px` }} role="group" aria-label="Cantidades y relaciones del ejemplo">
      {values.map((value, i) => <div className="motif-cord" key={i}>
        <div className="motif-line" style={{ height: `${42 + value / max * 80}px` }} aria-hidden="true"><span/></div>
        <strong>{number(amounts[i])}</strong>
        {labels && <span className="motif-label">{labels[i]}</span>}
        {details && <span className="motif-detail">{details[i]}</span>}
        {factor !== undefined && <span className="motif-factor">{number(value / factor)} × {number(factor * scale)}</span>}
      </div>)}
    </div></div>
    {showTotal && <p className="motif-equation"><span>La cuenta completa:</span> {amounts.map(number).join(' + ')} = <strong>{number(amounts.reduce((a,b) => a+b, 0))}</strong></p>}
    {factor !== undefined && <p className="motif-explanation">Cada cantidad se puede escribir como un múltiplo de <strong>{number(factor * scale)}</strong>. Por eso la relación es <strong>{values.map(v => number(v / factor)).join(' : ')}</strong>.</p>}
    <p className="caption">Dibujo para comparar cantidades. La longitud de las líneas no es una medida del objeto y las marcas no reconstruyen sus nudos.</p>
  </div>;
}

function Result({ row }: { row: Row | undefined }) {
  if (!row) return <p role="status">Esta relación no se puede comprobar solo con los números disponibles.</p>;
  const p = Number(row.p_holm_joint154_refined);
  const survives = p <= .05;
  return <div className="motif-result" aria-live="polite">
    <span className={`evidence-verdict ${survives ? 'supported' : ''}`}>{survives ? 'Aparece más de lo esperado al mezclar las cantidades' : 'La comparación no distingue este parecido del azar'}</span>
    <Bars unit={`Registros donde aparece la relación · ${row.n_eligible} se pudieron evaluar`}
      rows={[{ label: 'En los registros originales', value: Number(row.observed), accent: true },
        { label: 'Al mezclar las cantidades · promedio', value: Number(row.expected_refined) }]}/>
    <ControlRange row={row}/>
    <p>El control mezcla las mismas cantidades, conservando la información disponible, y vuelve a buscar la relación. Así vemos cuántos parecidos aparecerían sin la organización que estamos poniendo a prueba. Como buscamos muchas relaciones, exigimos una corrección que tenga en cuenta las 154 comparaciones antes de llamar significativa a una diferencia.</p>
    <details><summary>Ver la prueba y su límite</summary><p>p cruda: {row.p_raw_refined}; Holm conjunto: {p.toLocaleString('es', { maximumFractionDigits: 4 })}. B = {row.b_refined}. Cada ficha cuenta una vez. El nulo repite la misma búsqueda de ventanas y sentidos. Resultado exploratorio agregado; las coincidencias individuales no quedan validadas por este conteo.</p></details>
  </div>;
}

function Model() {
  const [part, setPart] = useState(0);
  const [category, setCategory] = useState(0);
  const [scale, setScale] = useState(0);
  const blocks = [
    { name: 'Servicios estatales', total: '1 500', description: 'El modelo vincula a 400 constructores con 400 personas que los abastecen; después aparecen dos grupos de 150 y dos de 200. Son tres parejas iguales, en cantidades distintas. ¿Se repite esa manera de agrupar los servicios?', values: [400,400,150,150,200,200], factor: 50, labels: stateServiceLabels },
    { name: 'Seis categorías locales', total: '1 380', description: 'Dentro de Huánuco, los servicios se reúnen en seis categorías: extraer, tejer, pastorear, producir alimentos, cazar y fabricar objetos. Cada una deja una forma numérica distinta. Esa diferencia nos permite hacer preguntas más precisas.', values: [360,440,240,180,40,120], factor: 20, labels: ['Extractores','Tejedores','Pastores','Productores','Cazadores','Artesanos'] },
    { name: 'Pareja de síntesis', total: '1 000', description: 'Al final aparecen 500 para el servicio militar y 500 para el sustento local. La pareja vuelve a relacionar dos funciones complementarias. ¿Habrá parejas iguales en los extremos de otros quipus? Encontrarlas todavía no nos diría para qué servían.', values: [500,500], factor: 500, labels: ['Servicio militar','Sustento local'] },
  ];
  const chosen = blocks[part];
  return <>
    <StorySection chapter="modelo" index={0} title="Una lectura histórica nos dio una pista." question="En 1549, autoridades chupaychas de Huánuco leyeron ante visitadores españoles los servicios registrados en un quipu. A partir de esa lectura, el modelo presentado por Alejo en la hackatón reconstruye cómo podían organizarse esas cuentas. ¿Qué podríamos reconocer de esa organización en otros quipus?" source={['BOOTCAMP','H-016']}>
      <div className="exhibit"><Choices items={blocks.map(b => b.name)} value={part} onChange={setPart} label="Partes del modelo etnohistórico"/>
        <div className="result-panel"><Stat value={chosen.total} label="total de servicios en esta parte del modelo"/><p aria-live="polite">{chosen.description}</p></div>
        <h3>Así se forma el total</h3><Motif values={chosen.values} labels={chosen.labels} factor={chosen.factor} details={part===0 ? stateServiceDetails : undefined} showTotal/><p className="caption">Actividades según la interpretación histórica de Huánuco. En otros quipus buscamos la relación numérica, sin asignarles automáticamente estos oficios.</p>
      </div>
      <Takeaway title="Cada relación abre una pregunta.">Si estas cuentas seguían una manera compartida de organizar servicios, quizá algunas relaciones reaparezcan en otras piezas. Empezamos por buscarlas por separado; después preguntamos si también aparecen juntas.</Takeaway>
    </StorySection>
    <StorySection chapter="modelo" index={1} title="¿Y si cambian los números, pero se conserva la relación?" question="Una población más pequeña podría necesitar menos trabajadores y conservar el mismo reparto. Por eso probamos duplicaciones, razones y repeticiones, además de las cantidades del modelo." source={['BOOTCAMP','H-016']}>
      <div className="exhibit"><Choices items={local.map(c => c.name)} value={category} onChange={setCategory} label="Categorías locales del modelo"/>
        <p aria-live="polite">{local[category].text}</p><Choices items={['Cantidades del modelo', 'Ejemplo: la mitad', 'Ejemplo: el doble']} value={scale} onChange={setScale} label="Cambiar la escala del esquema"/>
        <Motif values={local[category].values} labels={local[category].labels} factor={local[category].factor} scale={[1,.5,2][scale]} showTotal/>
        <p className="caption">Prueba otra escala: cambian las cantidades, pero se conserva su relación. Es una ilustración de lo que buscamos; este botón no vuelve a ejecutar las pruebas del corpus.</p>
      </div>
      <div className="order-comparison" role="group" aria-label="Ejemplo ilustrativo: mismas cantidades, distinto orden">
        <div><span className="status-label">EJEMPLO: LOS PRODUCTORES DEL MODELO</span><div className="order-values"><strong>40</strong><strong>40</strong><strong>40</strong><span>60</span></div><p>Tres cantidades iguales seguidas de una mayor.</p></div>
        <div><span className="status-label">LAS MISMAS CANTIDADES REORDENADAS</span><div className="order-values"><span>40</span><span>60</span><span>40</span><span>40</span></div><p>El total sigue siendo 180, pero el trío ya no está junto.</p></div>
      </div>
      <p className="caption">Ilustración del control, no un resultado del corpus. Una sola mezcla no demuestra nada: repetimos la búsqueda en miles de mezclas y comparamos cuántos registros conservan la relación.</p>
      <ModelComparison/>
      <ShuffleIllustration/>
      <div className="evidence-table-wrap"><table className="evidence-table"><caption>Tres preguntas para seguir la pista</caption><thead><tr><th>Dimensión</th><th>Qué nos preguntamos</th><th>Cómo evitamos engañarnos</th></tr></thead><tbody>
        <tr><td>Números y grupos</td><td>¿Se repiten estas relaciones en cuerdas vecinas?</td><td>Mezclamos las mismas cantidades y dejamos los huecos de información en su sitio.</td></tr>
        <tr><td>Orden</td><td>¿Importa dónde aparece cada cantidad?</td><td>Cambiamos el orden dentro de cada grupo, conservando sus cantidades.</td></tr>
        <tr><td>Color y espacio</td><td>¿El color y las separaciones acompañan las relaciones numéricas?</td><td>Reordenamos colores sin cambiar números y elegimos los huecos físicos antes de comprobar sus sumas.</td></tr>
      </tbody></table></div>
    </StorySection>
    <StorySection chapter="modelo" index={2} title="¿Qué tomamos del modelo para hacer la comparación?" question="Buscamos maneras de organizar las cantidades: parejas iguales, tríos y un orden entre categorías. Una pieza puede conservar esas relaciones aunque su cuenta total sea distinta de la de Huánuco." source={['BOOTCAMP','H-016']}>
      <Takeaway title="La decisión: conservar las cantidades registradas.">No exigimos que otros quipus sumen 4 000 ni completamos los valores del modelo para llegar a esa cifra. Comparamos las relaciones tal como están documentadas. Así evitamos fabricar un parecido al ajustar las cuentas.</Takeaway>
      <details className="method-note"><summary>Por qué aclaramos los totales 4 000, 3 880 y 4 028</summary>
      <p>Es una precaución de método. El total ideal, los servicios enumerados y el registro digital ampliado no incluyen exactamente lo mismo. Elegir un total cambiaría los porcentajes calculados sobre él; añadir cantidades para hacerlo cerrar podría cambiar también las relaciones que buscamos. La diferencia por sí sola no invalida el modelo ni es una evidencia de desciframiento.</p>
      <div className="exhibit"><Bars unit="Qué incluye cada total" rows={[
        { label: 'Planificación ideal', value: 4000 },
        { label: 'Los 23 servicios de la lectura histórica', value: 3880, accent: true },
        { label: 'Registro digital ampliado · 26 cuerdas principales', value: 4028 },
      ]} max={4200}/><p>La versión ampliada incluye tres cuerdas adicionales que suman 148: así se pasa de 3 880 a 4 028. La diferencia de 120 respecto del ideal queda sin resolver. Tampoco añadimos automáticamente el valor de las cuerdas hijas: podrían detallar una cantidad ya contada.</p></div>
      <Takeaway title="El dibujo tampoco era una regla de medir." kind="limit">Las separaciones del modelo ayudan a explicar cómo se organizan sus partes, pero no son distancias medidas. Para preguntar si otros quipus se organizaban así, necesitábamos volver a las medidas de los objetos arqueológicos.</Takeaway>
      </details>
    </StorySection>
  </>;
}

function Patterns({ data, error }: { data: JourneyData | null; error: string }) {
  const [category, setCategory] = useState(5);
  const [producer, setProducer] = useState(0);
  const [tolerance, setTolerance] = useState(0);
  const [cohort, setCohort] = useState(0);
  const [nullMode, setNullMode] = useState(0);
  const [state, setState] = useState(0);
  const [stateTolerance, setStateTolerance] = useState(3);
  const [stateCohort, setStateCohort] = useState(0);
  const [order, setOrder] = useState(0);
  const [limit, setLimit] = useState(0);
  const chosen = local[category];
  const isProxy = category === 2;
  const family = category === 3 && producer ? 'productores_tres_iguales_uno_mayor' : chosen.family;
  const row = data?.bootcamp.find(r => r.module === '20_local' && r.family === family && r.metric === tolerances[tolerance] &&
    r.cohort === (cohort ? 'protocolo_multibloque' : 'integras_conservadoras') && r.null === (isProxy ? 'subsidiarias' : nullMode ? 'orden_intragrupo' : 'agrupacion'));
  const localRows = data?.bootcamp.filter(r => r.module === '20_local' && r.family === family &&
    r.cohort === (cohort ? 'protocolo_multibloque' : 'integras_conservadoras') &&
    r.null === (isProxy ? 'subsidiarias' : nullMode ? 'orden_intragrupo' : 'agrupacion')) || [];
  const stateRows = data?.bootcamp.filter(r => r.module === '21_estatal' &&
    r.family === (state ? 'reserva_pareada_terminal' : 'tres_pares_estatales') &&
    r.cohort === (stateCohort ? 'protocolo_multibloque' : 'todas_limpias') && r.null === 'valores_ficha') || [];
  const stateRow = data?.bootcamp.find(r => r.module === '21_estatal' && r.family === (state ? 'reserva_pareada_terminal' : 'tres_pares_estatales') &&
    r.metric === tolerances[stateTolerance] && r.cohort === (stateCohort ? 'protocolo_multibloque' : 'todas_limpias') && r.null === 'valores_ficha');
  const limits = [
    ['Color y parejas', 'El modelo relaciona algunas parejas con hilos de dos colores o moteados. Esperábamos encontrarlos más a menudo en las parejas iguales del corpus. Las nueve comparaciones no mostraron ese aumento; en las parejas de los extremos fueron menos frecuentes. El color sí organiza otras posiciones, pero esta pista concreta no se confirmó.'],
    ['Las grandes separaciones', 'Si los huecos mayores separaban las grandes partes de la cuenta, podríamos comprobar las sumas a ambos lados. Solo 15 registros permitían elegir un mayor hueco sin empate, y siete permitían elegir los dos mayores. No encontramos una señal concluyente; faltan medidas para extender la pregunta al resto.'],
    ['Sierra y Costa', 'El contexto regional podía ayudar a interpretar las cuentas. Sin embargo, al comparar registros de tamaños semejantes no obtuvimos diferencias concluyentes. Las parejas en extremos también aparecen en Lima e Ica. Además, los 19 registros serranos conservados vienen todos de Leymebamba: no bastan para hablar de toda la Sierra.'],
    ['Lo que los números solos no dicen', 'Una cantidad aislada no permite reconocer cazadores o pastores si aceptamos otra escala. La comparación tentativa de padre e hija tampoco dio una señal. Eso nos recuerda el límite de esta búsqueda: comprobamos relaciones observables, pero no hemos demostrado todas las etapas de construcción ni los significados del modelo.'],
  ];
  return <>
    <StorySection chapter="patrones" index={0} title="¿Cuáles de aquellas relaciones volvían a aparecer?" question="Empezamos por las tres cantidades iguales de los artesanos. Contamos en cuántos registros aparecían y repetimos la búsqueda después de mezclar sus cantidades. Luego hicimos la misma pregunta para cada categoría." source={['H-016']}>
      <div className="exhibit"><Choices items={local.map(c => c.name)} value={category} onChange={setCategory} label="Relación local a contrastar"/>
        <p>{chosen.text}</p>
        {category === 3 && <Choices items={['Proporción 1:1:1:1,5', 'Trío igual + uno mayor']} value={producer} onChange={setProducer} label="Dos hipótesis de productores"/>}
        {category !== 4 && <><ToleranceChart rows={localRows} selected={tolerance} onSelect={setTolerance}/>
          <Choices items={['Todos los registros conservados', 'Solo los de varios bloques']} value={cohort} onChange={setCohort} label="Cohorte local"/>
          {!isProxy && <Choices items={['Concentración en grupos', 'Orden dentro del grupo']} value={nullMode} onChange={setNullMode} label="Pregunta del control nulo local"/>}
          {data ? <Result row={row}/> : <Unavailable error={error}/>}</>}
        {category === 4 && <Takeaway title="No contrastable numéricamente" kind="limit">Una cifra aislada no basta para distinguir una ocupación. Necesitamos relaciones o etiquetas externas adicionales.</Takeaway>}
        <p className="caption">«Exacto» pide que se cumpla la relación sin diferencias. Las otras opciones admiten un parecido más flexible. «Solo los de varios bloques» permite comprobar si la señal se mantiene en registros con una organización más cercana a la del modelo.</p>
        <details className="method-note"><summary>Cómo medimos el parecido y qué cambia cada control</summary><p>En las relaciones locales, la tolerancia mide la dispersión de razones max/min − 1; los valores de las ventanas son ≥10 y se admiten ambos sentidos de lectura. El control de concentración mezcla valores entre posiciones de toda la ficha. El de orden mezcla solo dentro de cada grupo: si esa mezcla conserva por construcción una propiedad, p=1 no la refuta. Los vínculos padre–hija usan una permutación de hijas. Son preguntas distintas.</p></details>
      </div>
      <Takeaway title="Algunas formas sí aparecían más de lo esperado.">Los tríos iguales y los tríos seguidos de una cantidad mayor conservaban una señal en las condiciones documentadas. Las razones de extractores y tejedores, y la comparación tentativa de cuerdas pastorales, no. Habíamos encontrado formas que merecían atención; sus actividades históricas seguían por demostrar.</Takeaway>
    </StorySection>
    <StorySection chapter="patrones" index={1} title="La siguiente pista estaba en las parejas." question="Los servicios estatales del modelo formaban tres parejas, y el cierre reunía otras dos cantidades iguales. ¿Reaparecían estas formas aunque las cantidades fueran diferentes?" source={['BOOTCAMP','H-016']}>
      <div className="exhibit"><Choices items={['Tres pares contiguos', 'Pareja en un extremo']} value={state} onChange={setState} label="Relación estatal o terminal"/>
        <p>Primero recordemos las cantidades del modelo. La búsqueda permite otras cantidades: comprueba si se mantiene la forma de las parejas.</p><Motif values={state ? [500,500] : [400,400,150,150,200,200]} factor={state ? 500 : 50} labels={state ? ['Servicio militar','Sustento local'] : ['Construcción','Sustento','Servicio real','Custodia real','Chachapoyas','Quito']} showTotal/>
        <ToleranceChart rows={stateRows} selected={stateTolerance} onSelect={setStateTolerance}/>
        <Choices items={['Todos los registros conservados', 'Solo los de varios bloques']} value={stateCohort} onChange={setStateCohort} label="Cohorte estatal"/>
        {data ? <Result row={stateRow}/> : <Unavailable error={error}/>}
        <p className="caption">Aquí mezclamos las cantidades conocidas de cada registro y volvemos a buscar las parejas. El porcentaje de parecido se calcula de otra manera que en los tríos locales; los detalles explican la diferencia.</p>
        <details className="method-note"><summary>Cómo medimos la diferencia entre parejas</summary><p>Usamos el error relativo simétrico 2|a−b|/(|a|+|b|). No equivale a la dispersión de razones de las pruebas locales. Las tres medias de pareja deben diferir entre sí al menos un 10 %. Los controles que mezclan solo dentro de cada grupo no superan la corrección de Holm; responden a la pregunta de orden interior, distinta de la concentración de parejas mostrada aquí.</p></details>
        <PairTolerance selected={stateTolerance} onSelect={setStateTolerance}/>
      </div>
      <Takeaway title="Las parejas daban una señal, con condiciones.">La señal de tres parejas se sostiene al admitir diferencias de hasta el 20 % según la regla de esta prueba. La pareja de un extremo depende de cuánto parecido aceptamos y qué registros incluimos: al 5 %, en el conjunto completo, no supera la corrección. Encontrar la forma todavía no identifica su función.</Takeaway>
    </StorySection>
    <StorySection chapter="patrones" index={2} title="¿Y si el orden de las seis categorías también importaba?" question="Volvimos a las seis sumas locales y encontramos un error nuestro: habíamos reunido de otra manera las últimas categorías. Eso cambiaba la forma que buscábamos. Corregimos la referencia y repetimos la misma prueba, con la misma exigencia." source={['H-010','H-016']}>
      <div className="exhibit"><div className="reference-correction"><div><span>Así las habíamos agrupado · con un error</span><strong>360 · 440 · 240 · 120 · 60 · 160</strong></div><div><span>Así quedan al respetar las seis categorías del modelo</span><strong>360 · 440 · 240 · 180 · 40 · 120</strong></div></div>
        <Choices items={['Un orden parecido', 'Un parecido más exigente']} value={order} onChange={setOrder} label="Umbral ordinal H6"/>
        <Bars unit="Registros con un orden parecido · 122 podían entrar en esta prueba" rows={[{ label: 'Encontrados al corregir la referencia', value: order ? 6 : 27, accent: true }, { label: 'Esperados al mezclar, conservando los datos ausentes', value: order ? .998499 : 8.394197 }]}/>
        <p>Con las seis categorías bien reunidas, encontramos 27 registros con un orden parecido, frente a unos ocho al mezclar. Al pedir un parecido más exigente, quedan seis, frente a uno esperado. La diferencia se mantiene después de la corrección de esta prueba; ninguna pieza por sí sola alcanza esa misma conclusión.</p>
        <details className="method-note"><summary>Ver los umbrales, los datos disponibles y la corrección</summary><p>Los dos criterios son correlación ordinal ρ≥0,85 y ρ≥0,95. La p ajustada de ronda es 0,036 con ambos umbrales y ambos nulos. De 331 fichas limpias, 122 tienen estructura suficiente; 62 presentan una ventana completa observada no constante. No saltamos valores ausentes para fabricar ventanas. Esta corrección de ronda es distinta de Holm-154 de las pruebas locales y estatales. Al excluir U —cuerdas sin acabado—, el criterio ρ≥0,95 deja de ser concluyente. Ninguna ficha individual supera toda la corrección de ronda.</p></details>
      </div>
      <Takeaway title="La corrección cambió lo que podíamos concluir.">Antes habíamos descartado esta pista. Con las categorías bien agrupadas, el orden aparece más de lo esperado en los controles. Eso merece seguir investigándose, aunque todavía no demuestre un orden exclusivo de Huánuco ni permita poner nombre a los oficios de otras piezas.</Takeaway>
    </StorySection>
    <StorySection chapter="patrones" index={3} title="¿Qué otras pistas habrían reforzado la interpretación?" question="Si también coincidían los colores, las grandes separaciones o la distribución regional, tendríamos razones adicionales para relacionar las piezas. Al comprobarlo, encontramos límites que había que conservar." source={['H-007','H-011','H-016']}>
      <div className="exhibit"><Choices items={limits.map(l => l[0])} value={limit} onChange={setLimit} label="Predicciones pendientes o no confirmadas"/><div className="explore-detail" aria-live="polite"><h3>{limits[limit][0]}</h3><p>{limits[limit][1]}</p></div></div>
    </StorySection>
  </>;
}

function Scope({ data, error }: { data: JourneyData | null; error: string }) {
  const [candidate, setCandidate] = useState(0);
  const profiles = [
    ['QU0184', '2 / 5', 'Reúne un orden parecido al de las seis categorías y tres parejas que cumplen la comparación más flexible. Si admitimos pequeñas diferencias en los tríos, aparece una tercera pista. Eso describe su parecido; todavía no demuestra que sus grupos tuvieran la misma función.'],
    ['QU0552', '2 / 5', 'Reúne tres cantidades iguales y una pareja en un extremo. Antes llamó nuestra atención también por un cambio en la dirección de sus nudos. Al retirar esa última pista, su prioridad pierde fuerza estadística: el parecido numérico no resuelve esa duda.'],
    ['QU0242', '0 / 5', 'No reúne estas cinco formas, aunque se mantuvo entre los candidatos al cambiar las decisiones de la selección anterior. Su interés viene de otras pistas, como las cuerdas hijas y sus vínculos con otras piezas. Necesitamos mirar más que las cantidades.'],
    ['QU0051', '1 / 5', 'Tiene una pareja en un extremo. Merece comprobarse junto con su construcción y contexto; dos cantidades iguales por sí solas no permiten llamarla reserva militar.'],
    ['QU0032', '0 / 5', 'Había llamado la atención por cambios que coinciden en nudos, color, altura y separación. No reúne estas cinco formas numéricas: es un buen ejemplo de por qué las pistas de construcción y las de cantidades deben comprobarse por separado.'],
  ];
  const significant = data?.bootcamp.filter(r => Number(r.p_holm_joint154_refined) <= .05).length;
  return <>
    <StorySection chapter="alcance" index={0} title="Después de estas pruebas, ¿qué habíamos aprendido?" question="Algunas maneras de repetir y ordenar cantidades aparecen más de lo esperado al mezclarlas. Ahora podemos señalar las relaciones, explicar cómo las pusimos a prueba y volver a comprobarlas. Falta saber qué significaban para quienes hicieron cada quipu." source={['H-010','H-015','H-016']}>
      <div className="exhibit">{data ? <div className="result-panel"><Stat value={`${significant} / ${data.bootcamp.length}`} label="comparaciones que conservan una señal tras corregir la búsqueda múltiple" note="Repetimos la búsqueda con 4 999 mezclas de control"/><div><h3>Cuatro formas que merecen atención</h3><p>Tres cantidades iguales; tres iguales y otra mayor; tres parejas; y una pareja en un extremo. Varias pruebas observan la misma forma con condiciones próximas, así que sus 21 resultados no equivalen a 21 descubrimientos distintos.</p></div></div> : <Unavailable error={error}/>}<p>El orden de las seis categorías aporta otra pista, comprobada con su propia prueba. También volvimos a las medidas físicas: al precisar qué cuerdas y registros se podían usar, se conservaron las diferencias de longitud y altura de nudos. Su interpretación se puede explorar al final del recorrido completo.</p></div>
      {data && <RelatedTests rows={data.bootcamp}/>}
      <Takeaway title="Podíamos mostrar algo más que un parecido.">Las relaciones tienen controles que otros pueden repetir y condiciones que se pueden discutir. Para relacionarlas con una misma función administrativa, aún necesitamos comprobarlas con evidencia independiente y contexto histórico.</Takeaway>
    </StorySection>
    <StorySection chapter="alcance" index={1} title="¿Qué piezas merecían una mirada más cercana?" question="Ya habíamos seleccionado cinco candidatos combinando cantidades, separaciones y construcción. Volvimos a ellos con estas nuevas relaciones: ¿reunían también las pistas del modelo?" source={['H-003','H-016']}>
      <div className="exhibit"><Choices items={profiles.map(p => p[0])} value={candidate} onChange={setCandidate} label="Comparar las cinco piezas con las relaciones del modelo"/><div className="result-panel" aria-live="polite"><Stat value={profiles[candidate][1]} label={`de las cinco formas buscadas aparecen en ${profiles[candidate][0]}`} note="Orden local, trío igual, trío con una cantidad mayor, tres parejas y pareja en un extremo"/><p>{profiles[candidate][2]}</p></div><p className="caption">Este recuento sirve para inspeccionar las piezas; no es una puntuación de certeza ni una nueva clasificación. Cuando faltan datos para una relación, eso tampoco demuestra que estuviera físicamente ausente.</p>{data && <CandidateStability rows={profiles.map(p => data.candidates.find(r => r.quipu_id === p[0])).filter((r): r is Row => !!r)} selected={candidate} onSelect={setCandidate}/>}</div>
    </StorySection>
    <StorySection chapter="alcance" index={2} title="Faltaba una pregunta: ¿las pistas aparecían juntas?" question="Encontrar cada forma en un conjunto distinto sería diferente de reconocerlas juntas en una misma pieza. Buscamos esa coincidencia y revisamos si algunas pistas estaban contando casi lo mismo." source={['H-016']}>
      <div className="two-findings"><div><span className="status-label">LO OBSERVADO</span><h3>Algunas pistas se reúnen</h3><p>Hay registros que reúnen varias formas. Pero tres cantidades iguales pueden ser también las tres primeras de un trío seguido de una mayor. Parte de la coincidencia nace de ese solapamiento.</p></div><div><span className="status-label">LO QUE FALTA</span><h3>La organización completa sigue abierta</h3><p>El orden de las seis categorías locales no aparece junto con las otras cuatro formas más de lo esperado. Además, reunir cuatro pistas deja de ser un resultado significativo al considerar las doce comparaciones realizadas.</p></div></div>
      <Takeaway title="La siguiente pregunta vuelve al objeto.">¿Qué podríamos observar en la construcción, la procedencia o la historia de estas piezas para relacionar su forma de contar con una misma actividad? Dejamos candidatos y relaciones comprobables para buscar esa respuesta.</Takeaway>
      <Sources ids={['BOOTCAMP','H-003','H-016']}/>
    </StorySection>
    <StorySection chapter="alcance" index={3} title="Qué sostiene este conjunto de pruebas sobre el modelo." question="Podemos responder con relaciones concretas y controles reproducibles. Aquí reunimos los resultados que se sostienen, lo que corregimos y las interpretaciones que siguen abiertas." source={['H-003','H-010','H-016','REPARTOS','SIMILARES']}>
      <Conclusions data={data} error={error}/>
    </StorySection>
  </>;
}

export default function BootcampChapters({ chapter, data, error }: { chapter: string; data: JourneyData | null; error: string }) {
  if (chapter === 'modelo') return <Model/>;
  if (chapter === 'patrones') return <Patterns data={data} error={error}/>;
  if (chapter === 'alcance') return <Scope data={data} error={error}/>;
  return null;
}

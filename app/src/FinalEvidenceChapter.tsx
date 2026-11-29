import { useState } from 'react';
import { ArrowDown } from 'lucide-react';
import { fmt } from './components';
import { Bars, Choices, StorySection, Takeaway, Unavailable } from './Story';
import Conclusions from './Conclusions';
import type { JourneyData } from './journey';
import { NetworkInspection } from './EvidenceExplorations';
import { ParentSumAnimation } from './MiniQuipu';

const treeExamples = [
  { cord: 71, total: 8, children: [2,1,1,4] },
  { cord: 74, total: 11, children: [1,1,1,2,2,4] },
  { cord: 152, total: 54, children: [3,10,1,10,30] },
];
const modelCases = [
  { name: 'Tres iguales', template: [[40,40,40]], description: 'Tres oficios del modelo registran 40 cada uno. Buscamos esa igualdad a cualquier escala.', family: 'artesanos_tres_iguales', metric: '0', module: '20_local', rule: 'Igualdad exacta' },
  { name: 'Tres iguales y una mayor', template: [[40,40,40,60]], description: 'En el modelo, tres servicios registran 40 y otro, 60. Buscamos un trío semejante seguido de una cantidad mayor, o su lectura inversa.', family: 'productores_tres_iguales_uno_mayor', metric: '0.1', module: '20_local', rule: 'Parecido local al 10 %' },
  { name: 'Tres parejas', template: [[400,400],[150,150],[200,200]], description: 'Los servicios estatales forman tres parejas, cada una en una magnitud distinta. Buscamos esa forma sin exigir los mismos números.', family: 'tres_pares_estatales', metric: '0.2', module: '21_estatal', rule: 'Parecido entre parejas al 20 %' },
  { name: 'Pareja en un extremo', template: [[500,500]], description: 'El modelo termina con dos cantidades iguales. Buscamos una pareja semejante al inicio o al final de otros registros.', family: 'reserva_pareada_terminal', metric: '0.1', module: '21_estatal', rule: 'Parecido entre parejas al 10 %' },
];

function CountTiles({ total, exact, approximate = 0, unit }: { total: number; exact: number; approximate?: number; unit: string }) {
  return <div className="evidence-tiles" role="img" aria-label={`${total} ${unit}: ${exact} coincidencias exactas, ${approximate} aproximadas, ${total - exact - approximate} sin coincidencia según la prueba`}>
    {Array.from({ length: total }, (_, i) => <span key={i} className={i < exact ? 'exact' : i < exact + approximate ? 'approximate' : ''}/>)}
  </div>;
}

export default function FinalEvidenceChapter({ data, error }: { data: JourneyData | null; error: string }) {
  const [tree, setTree] = useState(0);
  const [child, setChild] = useState<number | null>(null);
  const [network, setNetwork] = useState(0);
  const [model, setModel] = useState(0);
  const branch = treeExamples[tree];
  const childSum = branch.children.reduce((sum, value) => sum + value, 0);
  const target = network ? { q: 'QU0499', exact: 7, approximate: 8 } : { q: 'QU0487', exact: 11, approximate: 7 };
  const selected = modelCases[model];
  const row = data?.bootcamp.find(r => r.module === selected.module && r.family === selected.family && r.metric === selected.metric &&
    r.cohort === (selected.module === '20_local' ? 'integras_conservadoras' : 'todas_limpias') &&
    r.null === (selected.module === '20_local' ? 'agrupacion' : 'valores_ficha'));
  return <>
    <StorySection chapter="revalidacion" index={0} title="Una cuerda podía reunir la cuenta de sus hijas." question="En QU0333, de Nazca, algunas cuerdas tienen otras atadas a ellas. ¿El número de la cuerda principal es la suma de ese detalle?" source={['H-014']}>
      <div className="closing-case">
        <div className="closing-case-label"><strong>QU0333 · Nazca</strong><span>Una cuenta que podemos comprobar</span></div>
        <Choices items={treeExamples.map(t => `Cuerda ${t.cord} · valor ${t.total}`)} value={tree} onChange={value => {setTree(value);setChild(null);}} label="Elegir una cuenta documentada"/>
        <div className="closing-account" aria-live="polite">
          <div className="closing-parent"><span>Cuerda principal #{branch.cord}</span><strong>{branch.total}</strong><span>El valor que registra</span></div>
          <div className="closing-connector"><ArrowDown size={24}/><span>De ella cuelgan {branch.children.length} cuerdas hijas</span></div>
          <div className="closing-children">{branch.children.map((value,i) => <button key={i} aria-pressed={child === i} onClick={() => setChild(i)} aria-label={`Inspeccionar hija ${i+1}: valor ${value}`}><strong>{value}</strong><span>Hija {i+1}</span></button>)}</div>
          <p className="closing-equation">{branch.children.map((value,i) => <span className={`equation-term ${child === i ? 'inspected' : ''}`} key={i}>{i > 0 ? ' + ' : ''}{value}</span>)} = <strong>{childSum}</strong><span>La suma coincide con la cuerda principal.</span></p>
        </div>
        <p className="child-inspection" aria-live="polite">{child === null ? 'Toca una cuerda hija para localizar su aporte en la suma.' : `Hija ${child+1}: aporta ${branch.children[child]} de las ${childSum} unidades del detalle. «Hija» indica que está atada a la cuerda principal.`}</p>
        <ParentSumAnimation key={branch.cord} cord={branch.cord} total={branch.total} values={branch.children} selected={child} onSelect={setChild}/>
        <p className="closing-evidence-line"><strong>16 de 70</strong> cuerdas con varias hijas cumplen esta igualdad exacta.</p>
        <details className="method-note"><summary>Cómo comprobamos que merecía atención</summary>
          <CountTiles total={70} exact={16} unit="cuerdas padre evaluadas"/>
          <p className="caption">Cada cuadrado es una cuerda padre; los 16 verdes cumplen la igualdad. Se agrupan por resultado, sin representar el orden del objeto. El exceso supera el control tras buscar en 186 registros (p ajustada = 0,0093).</p>
        </details>
      </div>
      <Takeaway title="Hallazgo: un desglose numérico verificable.">Aquí podemos comprobar una suma entre cuerdas. Qué productos, personas o servicios contaba sigue abierto.</Takeaway>
    </StorySection>

    <StorySection chapter="revalidacion" index={1} title="La cuenta podía continuar en otro quipu." question="En Incahuasi comparamos las sumas de grupos de QU0502 con cantidades registradas en otras dos piezas. ¿El detalle de una reaparecía como resumen en otra?" source={['H-012']}>
      <div className="closing-case">
        <div className="closing-transfer">
          <div><span>Sumas de grupos en</span><strong>QU0502</strong></div>
          <div className="closing-transfer-link"><span>comparadas con</span><span aria-hidden="true">→</span></div>
          <div><span>Cantidades de cuerdas en</span><strong>{target.q}</strong></div>
        </div>
        <Choices items={['Comparar con QU0487', 'Comparar con QU0499']} value={network} onChange={setNetwork} label="Elegir la otra pieza de Incahuasi"/>
        <div className="closing-count-head" aria-live="polite"><strong>{target.exact + target.approximate} de 33</strong><span>sumas de grupo encuentran una cantidad correspondiente</span></div>
        <CountTiles total={33} exact={target.exact} approximate={target.approximate} unit="sumas de grupo evaluadas"/>
        <div className="closing-tile-key"><span><i className="exact"/>{target.exact} exactas</span><span><i className="approximate"/>{target.approximate} aproximadas</span><span><i/>{33 - target.exact - target.approximate} sin coincidencia</span></div>
        <p className="caption">Un cuadrado por suma evaluada, agrupados por resultado. Las flechas indican la comparación de cuentas, no el traslado histórico de objetos.</p>
        <details className="method-note"><summary>¿Cómo comprobamos que la conexión era especial?</summary><p>El detector se contrastó con 4 250 pares y tríos de control, incluidos conjuntos comparables por tamaño. Recuperó la red conocida de Puruchuco y señaló esta segunda cadena de Incahuasi. Las aproximaciones siguen la tolerancia declarada en el método; no se confunden con igualdades exactas.</p></details>
        <NetworkInspection target={target.q}/>
      </div>
      <Takeaway title="Hallazgo: relaciones de detalle y resumen entre piezas.">Algunas cuentas se relacionan más de lo esperado en los controles. Eso orienta la inspección de un archivo, sin traducir todavía su contenido.</Takeaway>
    </StorySection>

    <StorySection chapter="revalidacion" index={2} title="También reaparecían formas de organizar las cantidades de Huánuco." question="Una cuenta concreta puede comprobarse por suma. Para relacionar el corpus con el modelo, preguntamos qué formas se repetían más de lo esperado al mezclar las mismas cantidades." source={['H-010','H-016']}>
      <div className="closing-case">
        <Choices items={modelCases.map(c => c.name)} value={model} onChange={setModel} label="Elegir una relación del modelo"/>
        <p>{selected.description}</p>
        <div className="closing-template" role="group" aria-label="Cantidades de esta relación en el modelo de Huánuco">
          <span>En el modelo de Huánuco</span><div>{selected.template.map((group,i) => <div className="closing-template-group" key={i}>{group.map((value,j) => <strong key={j}>{fmt(value)}</strong>)}</div>)}</div>
        </div>
        {row ? <>
          <Bars unit={`Registros con esta forma · ${row.n_eligible} evaluables`} rows={[
            { label: 'En los registros originales', value: Number(row.observed), accent: true },
            { label: 'Promedio al mezclar · redondeado', value: Math.round(Number(row.expected_refined) * 10) / 10 },
          ]}/>
          <p className="closing-result"><strong>{Number(row.p_holm_joint154_refined) <= .05 ? 'La diferencia supera la corrección conjunta.' : 'La diferencia no supera la corrección conjunta.'}</strong> Condición mostrada: {selected.rule.toLowerCase()}.</p>
        </> : <Unavailable error={error}/>}
        <details className="method-note"><summary>¿Qué se sostiene y qué cambió al revisar?</summary>
          <p>Estas cuatro familias reúnen 21 comparaciones positivas de 154, con tolerancias y conjuntos que comparten datos. No son 21 descubrimientos independientes. Las condiciones negativas también se muestran en «Contrastar las relaciones».</p>
          <p>Además, corregir una referencia mal agrupada cambió nuestra conclusión sobre el orden de las seis categorías locales: aparecen 27 registros parecidos frente a 8,4 esperados. Esa prueba usa su propia corrección de ronda (p = 0,036); no valida piezas individuales ni un orden exclusivo de Huánuco.</p>
        </details>
      </div>
      <Takeaway title="Hallazgo: compatibilidad parcial con el modelo.">Las cuatro formas conservan una señal bajo condiciones concretas. Sus nombres históricos todavía no se pueden asignar a las cuerdas arqueológicas.</Takeaway>
    </StorySection>

    <StorySection chapter="revalidacion" index={3} title="Qué podemos afirmar después de este recorrido." question="Pasamos de un parecido visual a operaciones y relaciones que otros pueden volver a comprobar." source={['H-003','H-008','H-010','H-012','H-014','H-015','H-016','REPARTOS','SIMILARES']}>
      <Conclusions data={data} error={error}/>
      <details className="closing-secondary"><summary>Otras comprobaciones: construcción y evidencia física</summary>
        <p>Las mediciones físicas conservan señal tras precisar los filtros: en 154 de 184 registros las cuerdas anudadas son más cortas que las intactas sin nudos (3,89 cm de diferencia media); en otra muestra, 93 de 98 conservan la diferencia de altura entre tipos de nudo. Son indicios de construcción, sin demostrar una secuencia histórica única.</p>
        <p>Las pruebas de grupos de seis cuerdas y de cuerdas superiores que resumen grupos vecinos se conservan en las fuentes. Seis cuerdas dentro de un grupo no equivale a las seis categorías locales del modelo.</p>
      </details>
    </StorySection>
  </>;
}

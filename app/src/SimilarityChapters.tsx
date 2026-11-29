import type { JourneyData } from './journey';
import { StorySection, Takeaway, Unavailable } from './Story';
import { CategorySearch, BlockSearch, Neighbors } from './QuestionOne';
import { CandidateLedger, CategoryOverview, ClusterDiagnostics, ClusterMap, CoverageChart, RepartitionAudit } from './ResearchAtlas';
import VectorStructure from './VectorStructure';
import { useSimilarityEvidence, type SimilarityEvidence } from './similarityEvidence';
import './challenge.css';

type Props = { chapter: 'repartos' | 'familias'; journey: JourneyData | null };

/** Comparte gráficos y contratos con Reto; aquí siguen el orden de la investigación. */
export function SimilarityChapterContent({ chapter, journey, data, error = '' }: Props & { data: SimilarityEvidence | null; error?: string }) {
  const waiting = <Unavailable error={error}/>;
  return <div className="question-one">
    {chapter === 'repartos' ? <>
      <StorySection chapter={chapter} index={0} title="Ampliamos el parecido, sin exigir una copia." question="Las primeras pruebas buscaban formas precisas. ¿Y si otra población organizaba servicios parecidos con cantidades y proporciones distintas? Volvimos a cada categoría del modelo y conservamos también aproximaciones." source={['SIMILARES','PARCIALES','COBERTURA']}>
        {data ? <><CategorySearch data={data} journey={journey}/><details className="method-note"><summary>Ver el barrido completo de relaciones</summary><CategoryOverview data={data}/></details><details className="method-note"><summary>Qué recuperamos de las piezas incompletas</summary><CoverageChart data={data}/></details></> : waiting}
        <Takeaway title="Una tolerancia amplía la búsqueda; no demuestra el significado.">El selector muestra qué se conserva al admitir diferencias. Aprovechamos las partes legibles de 576 fichas y mostramos cuántas piezas permiten evaluar cada relación. Estos candidatos no heredan las pruebas de la cohorte anterior.</Takeaway>
      </StorySection>
      <StorySection chapter={chapter} index={1} title="Dos bloques podían compartir una manera sencilla de repartir." question="En vez de buscar siempre 4 000, probamos referencias de millares y millares más 500. Buscamos tramos contiguos entre grupos completos con sumas grandes y parecidas, y partes que encajaran en pasos de porcentaje sencillos." source={['REPARTOS','SEPARADORES']}>
        {data ? <BlockSearch data={data}/> : waiting}
        <Takeaway title="1 000 + 1 000 es una cuenta. «Estado + local» es una interpretación.">En QU0168 podemos localizar dos sumas iguales; en QU0120, dos sumas próximas. Los huecos y la pareja de cierre no confirman la arquitectura administrativa completa. Conservamos las cuentas sin asignarles esas funciones.</Takeaway>
      </StorySection>
      <StorySection chapter={chapter} index={2} title="Después le dimos al azar las mismas oportunidades." question="Elegir el mejor tramo facilita encontrar una coincidencia. Por eso los controles repitieron también la búsqueda de tramos, referencias y porcentajes. Revisamos tanto cada candidato como el resultado del conjunto." source={['REPARTOS']}>
        {data ? <RepartitionAudit data={data}/> : waiting}
        <Takeaway title="El control limita la conclusión, sin borrar el parecido.">QU0168 conserva respaldo al mezclar cantidades, pero no al mover grupos completos. QU0120 queda como candidato descriptivo. El barrido agregado no sostiene una regla general de reparto estatal y local.</Takeaway>
      </StorySection>
    </> : <>
      <StorySection chapter={chapter} index={0} title="Convertimos cada pieza en un perfil de características." question="Hasta aquí buscábamos relaciones sugeridas por Huánuco. Ahora preguntamos qué piezas se parecen entre sí: describimos repeticiones, color, jerarquía, huecos y construcción, sin usar el modelo para formar los grupos." source={['SIMILARES','PARCIALES']}>
        {data ? <><VectorStructure data={data}/><ClusterMap data={data}/></> : waiting}
        <Takeaway title="Los grupos reúnen perfiles; todavía no nombran géneros históricos.">El mapa permite explorar 292 piezas comparables. La referencia virtual de Huánuco se proyecta después y no participa en el agrupamiento. La cercanía dibujada resume parte de la información; la comparación utiliza las distancias completas.</Takeaway>
      </StorySection>
      <StorySection chapter={chapter} index={1} title="La separación del dibujo también necesitaba controles." question="El primer clustering no había justificado familias naturales. Repetimos la búsqueda con rasgos parciales y controles de disponibilidad; después variamos los rasgos y las piezas para ver cuánto cambiaban los grupos." source={['SIMILARES','H-009']}>
        {data ? <ClusterDiagnostics data={data}/> : waiting}
        <Takeaway title="La evidencia depende de qué rasgos podemos comparar.">Con amarres y giro de cuerdas, la partición de 270 y 22 piezas conserva señal bajo su control de selección. Eso no prueba dos clases administrativas. Sin esos campos, la partición principal no cumple el tamaño mínimo y se mantiene solo como exploración.</Takeaway>
      </StorySection>
      <StorySection chapter={chapter} index={2} title="Volvimos a Huánuco y cruzamos las pistas." question="Buscar vecinos del modelo es distinto de formar grupos. Comparamos lo conocido por familias de rasgos y revisamos si los vecinos coincidían con los repartos y con los cinco candidatos ya investigados." source={['SIMILARES','REPARTOS','H-003']}>
        {data ? <><Neighbors data={data}/><CandidateLedger data={data}/></> : waiting}
        <Takeaway title="Surgen prioridades nuevas, sin convertir la tabla en otro Top 5.">QU0151 encabeza la vecindad combinada de la referencia de 23 servicios. QU0184 conecta vecindad, agrupamiento y un reparto bajo una tolerancia más amplia. Las columnas comparten datos: no son confirmaciones independientes ni una traducción del modelo.</Takeaway>
      </StorySection>
    </>}
  </div>;
}

export default function SimilarityChapters(props: Props) {
  const { data, error } = useSimilarityEvidence();
  return <SimilarityChapterContent {...props} data={data} error={error}/>;
}

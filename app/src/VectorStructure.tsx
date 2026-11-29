import { useState } from 'react';
import { ArrowRight } from 'lucide-react';
import { Choices } from './Story';
import type { AtlasEvidence } from './ResearchAtlas';

const families=[
  {name:'Repeticiones',keys:['adjacent_pair_fraction','trio_fraction','trio_larger_fraction']},
  {name:'Series de parejas',keys:['state_pairs_fraction']},
  {name:'Cantidades redondas',keys:['mult10_fraction']},
  {name:'Color',keys:['color_switch_fraction','compound_color_fraction','color_ABAB4_fraction']},
  {name:'Jerarquía de cuerdas',keys:['subsidiaries_per_L1_recorded','parent_L2_equal_fraction']},
  {name:'Separaciones físicas',keys:['observed_gap_max_over_median']},
  {name:'Construcción',keys:['attachment_R_fraction','twist_S_fraction']},
];
const fields:Record<string,{label:string;meaning:string;scaled?:boolean}>={
 adjacent_pair_fraction:{label:'Pares semejantes',meaning:'Fracción de parejas vecinas evaluables, dentro de un grupo, cuyas cantidades difieren como máximo un 10 % según el error simétrico.'},
 trio_fraction:{label:'Tríos semejantes',meaning:'Fracción de ventanas de tres cantidades evaluables dentro de un grupo que se parecen con el margen del 10 %.'},
 trio_larger_fraction:{label:'Trío y una mayor',meaning:'Fracción de ventanas evaluables donde hay tres cantidades semejantes y otra al menos 1,25 veces su media, en cualquiera de los dos sentidos.'},
 state_pairs_fraction:{label:'Tres parejas',meaning:'Fracción de ventanas evaluables de seis cuerdas con tres parejas semejantes (margen del 20 %) y magnitudes distintas entre parejas. No les asigna funciones estatales.'},
 mult10_fraction:{label:'Múltiplos de 10',meaning:'Fracción de cantidades observadas de al menos 10 que son múltiplos de 10: por ejemplo, 20, 50 o 100. No mide por sí sola planificación.'},
 color_switch_fraction:{label:'Cambios de color',meaning:'Fracción de transiciones evaluables entre cuerdas consecutivas donde cambia el color registrado. No interpreta qué significa ese color.'},
 compound_color_fraction:{label:'Colores compuestos',meaning:'Fracción de códigos de color completos que registran combinaciones barber-pole o moteadas.'},
 color_ABAB4_fraction:{label:'Alternancia A–B–A–B',meaning:'Fracción de ventanas evaluables de cuatro cuerdas que alternan entre dos colores distintos.'},
 subsidiaries_per_L1_recorded:{label:'Hijas por principal',meaning:'Cantidad de hijas L2 registradas por cuerda principal, transformada como r / (1 + r) para usar una escala comparable. Cero indica ninguna hija registrada, no ausencia física demostrada.',scaled:true},
 parent_L2_equal_fraction:{label:'Padre = suma de hijas',meaning:'Fracción de relaciones evaluables donde la cantidad del padre coincide con la suma de todas sus hijas L2 conocidas.'},
 observed_gap_max_over_median:{label:'Prominencia del hueco',meaning:'Cociente entre el mayor hueco medido disponible y la mediana de los huecos observados. Se transforma con log(r) / (1 + log(r)). No garantiza conocer el mayor hueco de toda la pieza.',scaled:true},
 attachment_R_fraction:{label:'Amarres R',meaning:'Proporción R / (R + V) entre los amarres registrados. R y V son formas de anclar una cuerda; los códigos desconocidos se omiten.'},
 twist_S_fraction:{label:'Giro S',meaning:'Proporción S / (S + Z) del giro de las cuerdas registrado como TWIST. Es distinto de la dirección de los nudos.'},
};
const format=(v:number,d=3)=>v.toLocaleString('es',{maximumFractionDigits:d});
export default function VectorStructure({data}:{data:AtlasEvidence}){
 const [q,setQ]=useState(1),[view,setView]=useState(0),[selected,setSelected]=useState('mult10_fraction');
 const ids=['QU0168','QU0184','QU0152','QU0442'];
 const point=data.atlas.views[view?'estructura_exploratoria':'con_construccion'].points.find(p=>p.q===ids[q])!;
 const groups=families.filter(g=>!view||g.name!=='Construcción');
 const keys=groups.flatMap(g=>g.keys);
 const active=keys.includes(selected)?selected:'mult10_fraction';
 const value=point.features[active],field=fields[active];
 return <div className="exhibit vector-exhibit"><div className="exhibit-header"><div><span className="mono">ASÍ SE CONSTRUYE CADA PUNTO DEL MAPA</span><h3>Un quipu se convierte en una ficha de características.</h3></div><Choices items={['13 casillas · incluye amarre y giro','11 casillas · vista base']} value={view} onChange={setView} label="Elegir estructura del vector"/></div>
 <div className="vector-process"><span>Quipu</span><ArrowRight size={16}/><span>Medir relaciones observables</span><ArrowRight size={16}/><strong>Vector: una lista de medidas</strong><ArrowRight size={16}/><span>Comparar y agrupar</span></div>
 <p>Cada casilla describe una propiedad de la pieza, no una cuerda. Conservamos el mismo orden de casillas para todos los quipus. Así podemos comparar qué tan distintas son sus características.</p>
 <Choices items={ids} value={q} onChange={setQ} label="Elegir un vector real para explorar"/>
 <div className="vector-notation" aria-label={`Vector de ${point.q} con ${keys.length} casillas`}><strong>v({point.q})</strong><span>= [</span>{keys.map((key,i)=><button key={key} aria-pressed={active===key} onClick={()=>setSelected(key)} aria-label={`Casilla ${i+1}: ${fields[key].label}, ${point.features[key]===null?'dato no disponible':format(point.features[key]!)}`} className={point.features[key]===null?'vector-na':''}>{point.features[key]===null?'NA':format(point.features[key]!)}{i<keys.length-1?',':''}</button>)}<span>]</span></div>
 <p className="caption">Vector real usado en el agrupamiento, redondeado solo para mostrarlo. Toca una casilla para leer qué mide.</p>
 <div className="vector-families">{groups.map(g=><div key={g.name}><h4>{g.name}</h4><div>{g.keys.map(key=><button key={key} aria-pressed={active===key} onClick={()=>setSelected(key)} className={point.features[key]===null?'vector-na':''}><span className="mono">{String(keys.indexOf(key)+1).padStart(2,'0')}</span><span>{fields[key].label}</span><strong>{point.features[key]===null?'NA':format(point.features[key]!)}</strong></button>)}</div></div>)}</div>
 <div className="vector-explanation" aria-live="polite"><span className="mono">CASILLA {String(keys.indexOf(active)+1).padStart(2,'0')} · {point.q}</span><h4>{field.label}</h4><p>{field.meaning}</p><p><strong>{value===null?'NA: no hay un valor utilizable para esta comparación.':field.scaled?`${format(value)} es el valor en la escala transformada.`:`${format(value)} equivale a ${format(value*100,1)} % de los casos evaluados en esta pieza.`}</strong> {value===null?'Puede faltar el dato o no haber suficientes observaciones. No lo sustituimos por cero.':value===0?'Cero sí es un resultado observado para esta medida; no significa que falte el dato.':''}</p></div>
 <details><summary>¿Por qué 13 casillas, si habíamos construido 18 descriptores?</summary><p>Para agrupar usamos 11 rasgos estructurales y, en la vista ampliada, dos constructivos. Dejamos fuera los dos perfiles de parecido con las seis magnitudes de Huánuco, el descriptor de orden de las tres parejas y las diferencias de las parejas inicial/final. No usamos pertenencia al Top 5, procedencia, tamaño absoluto ni p-valores para formar los grupos.</p><p>Los porcentajes ya están entre 0 y 1. Transformamos las medidas de hijas por principal y de huecos para que no dominen solo por su escala numérica. Los NA conservan su lugar y no se convierten en una ausencia física.</p></details>
 <details><summary>¿Cómo comparamos dos vectores?</summary><p>Usamos las casillas conocidas en ambas piezas, con cobertura mínima compartida. Calculamos diferencias dentro de cada familia y luego promediamos las familias disponibles: así tres medidas de color no pesan tres veces más que una familia con una sola medida. Una distancia pequeña significa parecido en lo que pudimos comparar, no una probabilidad de compartir función histórica.</p><p>Antes del ajuste también exigimos un soporte mínimo por medida. De 576 fichas elegimos un representante por pieza: 571 piezas distintas. Las 292 con cobertura compartida suficiente entraron en el clustering; las demás siguen disponibles para otras comparaciones.</p></details>
 </div>;
}

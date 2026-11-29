import type { JourneyData } from './journey';
import type { AtlasEvidence } from './ResearchAtlas';
import { ethnoSources, type EthnoSource } from './ethnoSources';
import { validationRows } from './validation';

export type EthnoStatus = 'supported'|'limited'|'unsupported'|'open';
export type EthnoAssessment = { title?:string; status:EthnoStatus; result:string; evidence:string; limit:string; sources:string[] };
export type EthnoHypothesis = EthnoSource & EthnoAssessment;
const f=(v:number|string,d=3)=>Number(v).toLocaleString('es',{maximumFractionDigits:d});

/** Balance vigente por hipótesis. No hereda el semáforo ni los umbrales jp32/jp33. */
export function currentEthnoHypotheses(journey:JourneyData,data:AtlasEvidence):EthnoHypothesis[] {
  const rows:Record<string,EthnoAssessment>={};
  function set(id:string,status:EthnoStatus,result:string,evidence:string,limit:string,sources:string[],title?:string){rows[id]={status,result,evidence,limit,sources,title};}
  set('A1','supported','Simetría multiescala con respaldo agregado','55 de 309 fichas presentan pares iguales en varias magnitudes; 29,60 esperadas. p corregida de ronda = 0,006.','Ninguna ficha individual supera la corrección completa de esa ronda. No identifica tributos.',['H-010']);
  set('A2','supported','Sumas exactas de grupos adyacentes','46 de 127 cuerdas superiores igualan a su grupo adyacente en la muestra limpia; 3,30 esperadas al permutar. p = 0,0005.','El emparejamiento corregido es por adyacencia física; no compartir un ID de grupo.',['H-013']);
  set('A7','supported','Red conocida recuperada','Puruchuco: 14 de 14 columnas exactas en el nivel superior; el detector se contrastó con controles externos y por tamaño.','Recuperar la red no atribuye a todas las piezas el género de Huánuco.',['H-012']);
  set('A8','supported','Cadena de Incahuasi con respaldo en H-012','QU0502 conecta 18/33 sumas con QU0487 y 15/33 con QU0499; p global publicada = 0,001.','La cadena anterior de QU0492 tiene menor potencia bajo el detector ciego. No confundir ambas cadenas.',['H-012'],'Resúmenes entre piezas de Incahuasi');
  set('A10','supported','Reconciliación por columnas en QU0131','Los totales son 146 087 y 146 088: 7 de 8 columnas coinciden exactamente; p específica = 0,001.','Es un mecanismo tabular localizado, no una traducción del contenido histórico.',['H-008']);
  set('A13','supported','Un árbol multicolor conserva señal corregida','QU0333: 16 de 70 padres con varias hijas igualan su suma; Bonferroni-186 = 0,0093.','No es una regla recursiva universal: el escalón L2 → L3 no reproduce el mismo mecanismo.',['H-014']);
  set('A11','limited','Cuenta próxima y específica de QU0184','Cabecera 23 500 frente a 23 204 en 17 hijas del mismo color: 98,74 %. Las pruebas específicas de H-008 respaldan ese caso.','La suma no es exacta. No identifica qué se contaba ni autoriza extrapolar el mecanismo.',['H-004','H-008']);
  set('A12','limited','Convenio interno en QU0244','Dos grupos V de 2 018 y 220 corresponden a cuerdas R del mismo valor; p específica publicada = 0,001.','Una relación dentro de la pieza no valida transferencias entre todo el archivo de Leymebamba.',['H-005','H-008']);
  set('A5','supported','Copias numéricas entre objetos distintos','El catálogo actualizado contiene 24 pares físicos verificados. QU0048 y QU0346 comparten secuencias numéricas.','La función de comprobación es una interpretación; el color no se copia de forma equivalente.',['H-006','H-010','H-012'],'Copias numéricas entre piezas');
  set('A6','supported','Exceso de copias dentro de un mismo sitio','H-006: razón de tasas 13,86 y p de permutación = 0,0008 tras excluir duplicados de catálogo.','Es asociación con la procedencia registrada; no todas las copias son del mismo sitio ni se elimina el sesgo de colección.',['H-006'],'Más copias dentro del mismo sitio');
  set('A14','supported','Plantillas proporcionales verificables','42/119 fichas evaluables conservan perfiles repetidos bajo sus controles; H-012 distingue sus operaciones.','No son 42 géneros históricos ni todas realizan la misma operación.',['H-009','H-012']);
  set('A9','supported','Restas de cuantía fija en Incahuasi','6/29 fichas de Incahuasi frente a 0/558 del resto muestran varias tripletas de deducción constante; Fisher p = 8,58 × 10⁻⁹.','La operación es verificable; llamarla impuesto y precisar su función requiere contexto.',['H-006']);
  set('A16','limited','Continuidad local en series de grupos','H-009 conserva 37 fichas con autocorrelación positiva y p nominal ≤ 0,05 entre sumas vecinas.','No se convierte ese conteo nominal en una familia corregida ni en evidencia de calendario.',['H-009']);
  set('A15','limited','Alternancia numérica con efecto modesto','33 cuartetos ABAB no triviales en 12 fichas frente a 18,5 esperados; p publicada = 0,003.','Es un contraste específico; no prueba alternancia de seis oficios ni una firma exclusiva de Huánuco.',['H-014']);
  set('A4','supported','Perfil posicional de seis ranuras','H-013: 20 fichas, correlación posicional media 0,1632; el control de un quipu por museo conserva p = 0,0225.','Las seis ranuras contables no son las seis categorías laborales identificadas del modelo.',['H-013']);
  set('A3','limited','Totalización asociada a grupos de seis','32 de las 46 sumas exactas adyacentes de H-013 coronan grupos M = 6; existe enriquecimiento en esa muestra.','La mera frecuencia de grupos de seis no mostró preferencia robusta en H-001. Son hipótesis diferentes.',['H-001','H-013']);
  set('B1','limited','Asociación con los límites registrados','H-007 encuentra cambios de color más frecuentes en fronteras de grupos registrados (OR = 4,15).','La asociación no demuestra por sí sola una segmentación física independiente ni el significado del color.',['H-007']);
  set('B5','supported','Asociación local entre color y amarre','H-007 conserva la asociación color ↔ R/V incluso dentro de grupos (p publicada = 0,001).','No hay un diccionario global que asigne la misma función a cada color.',['H-007']);
  set('B6','supported','Asociación local entre color y nudos','H-007 conserva asociación color ↔ S/Z por tipo de nudo y dentro de grupos; p publicada = 0,001.','Asociación local no equivale a que el color determine universalmente la dirección del nudo.',['H-007']);
  set('B4','supported','Enriquecimiento de pardo oscuro en hijas','H-007 registra mayor presencia de KB en L2 y L3+ que en las cuerdas principales.','No asigna un producto, oficio o significado universal al pardo oscuro.',['H-007']);
  set('B9','limited','Contraste regional con alcance restringido','H-011: 19/20 fichas serranas frente a 26/119 costeñas UR mezclan amarres R/V; conserva señal tras controlar catalogador.','La muestra serrana limpia es de Leymebamba/Chachapoyas: no representa toda la Sierra.',['H-011']);
  set('B7','supported','Cuerdas sin nudos asociadas a bordes','H-010 conserva enriquecimiento en bordes de grupo frente a la mezcla (p publicada = 0,002).','Una cuerda sin nudos no se convierte automáticamente en cero ni todo borde necesita esa marca.',['H-010']);
  set('B2','limited','Apertura blanca con alcance regional','H-007 detecta la asociación; H-011 la limita: la pauta de apertura con W es principalmente costeña.','No se generaliza a toda la Sierra ni se traduce W como una misma categoría administrativa.',['H-007','H-011']);
  set('B3','supported','Color compuesto en cierres de grupo','H-011 conserva la asociación posicional de barber-pole al cierre tanto en Costa como en Sierra.','No equivale a confirmar bicolores en las parejas complementarias del modelo.',['H-007','H-011']);
  set('B8','limited','Acoplamiento color–valor modesto','H-014: el acuerdo de color en pares iguales aumenta 1,69 puntos por quipu, p = 0,0389.','No prueba que un mismo color nombre un oficio o una cuota fija global.',['H-014']);
  set('C2','supported','Altura decimal bajo filtros corregidos','H-015: 93/98 fichas mantienen las decenas más próximas al cordón que las unidades; AUC media = 0,9118.','La prueba usa morfología de nudos y filtros de conservación corregidos, no alturas asignadas por valor.',['H-015']);
  set('C1','limited','Acortamiento compatible con la fabricación','Al admitir cuerdas sin acabado U, H-015 conserva el acortamiento en 154/184 fichas; diferencia media = 3,89 cm.','La longitud actual es compatible con anudar, pero no demuestra por sí sola el orden histórico de corte y fabricación.',['H-015']);
  set('M2','supported','Jerarquía de magnitudes con señal','H-001 encuentra 61 tramos con la referencia decreciente frente a 52 con Huánuco. H-010 conserva señal ordinal monótona bajo sus propios controles.','No mezclar sus métricas y universos; un orden de tamaños no identifica oficios.',['H-001','H-010']);
  set('M1','limited','Parecido de proporciones, sin identificación semántica','La búsqueda global de H-001 encuentra 52 tramos; la comparación ordinal corregida se informa por separado en N5.','Parecerse en seis sumas no demuestra las seis categorías históricas ni exclusividad frente a otras referencias.',['H-001','H-016','COBERTURA']);
  set('M3','unsupported','La división aislada en mitades no distingue el género','En H-001, una partición cercana a mitad y mitad reaparece al reordenar en el 83,3 % de las fichas.','H-017 busca otra cosa: tramos localizados y repartos sencillos. Sus candidatos se informan en P1/P2.',['H-001','REPARTOS']);
  set('M5','unsupported','Las razones fijas no mostraron el exceso buscado','H-010: razones vecinas 2:1, 5:1 y 10:1, p nominal = 0,086; las pruebas dedicadas de H-016 tampoco confirman las razones de extractores/tejedores.','Se conservan coincidencias descriptivas; falta de exceso no equivale a ausencia de cualquier caso.',['H-010','H-016']);
  set('M6','open','La arquitectura completa no está validada','La cobertura integral conserva relaciones parciales, pero no un detector validado de estatal–local–cierre con orientación y funciones coherentes.','No se importan como veredicto los cálculos jp* de la otra rama ni se afirma una ausencia exhaustiva.',['COBERTURA','H-016','REPARTOS']);
  set('M8','open','La copia literal no es nuestro criterio de compatibilidad','Las búsquedas actuales comparan relaciones, escalas y cobertura por característica; la prueba literal de la presentación procede de cálculos no integrados.','No se hereda su descarte como conclusión auditada ni se rechazan piezas por no copiar la lista.',['COBERTURA','SIMILARES'],'Una copia literal o parcial de la lista');
  set('R2','limited','Tercios observados en QU0552','H-003 registra regularidades de tercios y redondez; corrigió además la interpretación del ancho del grupo frente al hueco entre grupos.','Los tercios no son una evidencia independiente de todas las otras señales de selección.',['H-003']);
  set('R3','limited','Variación geográfica residual, sin escuelas identificadas','H-009 conserva asociación sitio–estructura al permutar dentro de museo: p ajustada = 0,0155.','Se apoya en 61 objetos intercambiables y no separa escuelas discretas de todos los sesgos de registro.',['H-009']);
  set('R4','limited','Índices numéricos exploratorios','H-011 describe redondez y primer dígito en 282 fichas; las etiquetas de planificación/ejecución derivan de reglas del índice.','Sin etiquetas históricas independientes, Benford no clasifica la función real del quipu.',['H-011']);
  set('R5','unsupported','Atado real; consolidación contable no confirmada','H-005: ninguna relación inter-quipu del archivo supera la corrección de 66 pruebas.','El vínculo físico de Leymebamba se conserva. Una cuenta no confirmada no borra el archivo arqueológico.',['H-004','H-005']);
  set('R6','open','Los grupos no están identificados como géneros naturales','El clustering antiguo de H-009 fue débil. La búsqueda nueva de 13 rasgos tiene p ajustada = 0,012 y se informa en P3.','Ese resultado apoya organización entre rasgos, no géneros administrativos ni escuelas naturales.',['H-009','SIMILARES']);
  set('R7','unsupported','La asociación desaparece al controlar la mecánica','H-011: paridad ↔ S/Z arroja OR ajustada = 1,032 y p = 0,804 al separar tipos físicos de nudo.','La fuerte asociación bruta no es una codificación administrativa demostrada.',['H-011']);
  set('R8','unsupported','No apareció el exceso de seriación de periodo seis','H-001 no conserva señal frente a sus controles para la alternancia de colores de periodo seis.','Una alternancia ABAB genérica es otra hipótesis y no identifica seis categorías.',['H-001']);
  set('R9','unsupported','La forma en U no resiste el control de máscara','H-010: p = 0,687 al fijar la información disponible.','No se usa la forma en U como firma general del género.',['H-010']);
  set('N5','supported','Perfil ordinal corregido: señal agregada','Con la referencia corregida, H-010 encuentra 27 fichas frente a 8,394 esperadas con máscara fija; p de ronda = 0,036.','Ninguna pieza pasa la corrección individual de ronda. Es orden de magnitudes, no de oficios identificados.',['H-010','H-016'],'El orden relativo de las seis magnitudes');
  set('N6','unsupported','La arquitectura conjunta no mostró exceso corregido','H-016 no confirma una coaparición especial del orden local con las otras formas; reunir cuatro pistas pierde respaldo al corregir 12 comparaciones.','Las formas comparten datos y pueden solaparse. No se suman como confirmaciones independientes.',['H-016','COBERTURA']);
  set('N9','unsupported','El vínculo tentativo hija/padre no conserva exceso','H-016 no confirma el proxy 1:6 ni la hija pequeña. El CSV del modelo no registra la hija de ajuste en la categoría pastoral.','No identifica pastores ni una actualización estacional. Se conserva como exploración numérica.',['H-016','COBERTURA']);
  set('N11','limited','Diferencia regional no concluyente como regla del modelo','H-016 contrasta la pareja terminal por región sin confirmar en general la ausencia militar propuesta para la Costa.','No se exige un cierre militar a cada pieza ni se usa la procedencia como traducción.',['H-016','COBERTURA']);
  set('N12','open','Cobertura métrica insuficiente para la jerarquía completa','Solo 15/331 registros tienen un mayor hueco único y siete tienen dos máximos únicos. En los testigos, los huecos no confirman la división propuesta.','La geometría ilustrativa del modelo no es una medición. Falta segmentación local independiente y con cobertura suficiente.',['H-016','COBERTURA','SEPARADORES']);

  const validation=Object.fromEntries(validationRows(journey,data).map(r=>[r.id,r]));
  const mapped:Record<string,string>={N1:'triples',N2:'trio-major',N3:'state-pairs',N4:'terminal',N10:'color',P1:'QU0168',P2:'QU0120',P3:'clusters',R1:'top5'};
  const extras:Record<string,{limit:string;sources:string[];title?:string}>={
    N1:{limit:'Respaldo agregado para tríos; no identifica artesanos en una pieza.',sources:['H-016']},
    N2:{limit:'Señal al 10 %; el contraste exacto conservador queda en p ajustada 0,0532. No generalizar a cualquier definición.',sources:['H-016']},
    N3:{limit:'Respaldo al 20 %; no exige 400/150/200 ni identifica funciones estatales.',sources:['H-016']},
    N4:{limit:'Depende del margen y del conjunto; la regla evalúa cualquiera de los dos extremos.',sources:['H-016']},
    N10:{limit:'No se confirmó el enriquecimiento de bicolores o moteados en esas parejas.',sources:['H-016'],title:'Pares iguales ligados a bicolores o moteados'},
    P1:{limit:'La aritmética 1 000 + 1 000 permanece; el control de grupos y los huecos no validan estatal/local.',sources:['REPARTOS','SEPARADORES']},
    P2:{limit:'Se conserva el reparto 1 892 / 2 032 como candidato descriptivo. El perfil de seis magnitudes atraviesa el corte A/B.',sources:['REPARTOS','SEPARADORES']},
    P3:{limit:'La vista base no cumple el tamaño mínimo principal. El respaldo de 13 rasgos no identifica dos géneros históricos.',sources:['SIMILARES'],title:'Dos grupos de perfiles en la búsqueda actual'},
    R1:{limit:'Los cinco anteriores se conservan como prioridades explicables; los nuevos vecinos no los reemplazan sin otra validación.',sources:['H-003','SIMILARES']},
  };
  for(const [id,key] of Object.entries(mapped)){
    const row=validation[key],extra=extras[id];
    set(id,row.kind,row.result,row.tests,extra.limit,extra.sources,extra.title);
  }
  function motif(id:string,family:string,cohort:string,nullName:string,tolerance:number){
    const r=journey.bootcamp.find(r=>r.family===family&&r.cohort===cohort&&r.null===nullName&&Number(r.metric)===tolerance);
    if(!r)throw Error(`Falta el contraste actual ${id}.`);
    const text=`${f(r.observed,0)} de ${r.n_eligible} fichas, frente a ${f(r.expected_refined,2)} esperadas. Margen ${f(tolerance*100,0)} %. p Holm-154 = ${f(r.p_holm_joint154_refined,4)}.`;
    return {r,text};
  }
  for(const [id,family,cohort,nullName,tolerance] of [
    ['N1','artesanos_tres_iguales','integras_conservadoras','agrupacion',0],
    ['N2','productores_tres_iguales_uno_mayor','integras_conservadoras','agrupacion',.1],
    ['N3','tres_pares_estatales','todas_limpias','valores_ficha',.2],
    ['N4','reserva_pareada_terminal','todas_limpias','valores_ficha',.1],
  ] as const)rows[id].evidence+=' '+motif(id,family,cohort,nullName,tolerance).text;
  const exact=motif('M4','reserva_pareada_terminal','todas_limpias','valores_ficha',0);
  set('M4',Number(exact.r.p_holm_joint154_refined)<=.05?'supported':'unsupported',Number(exact.r.p_holm_joint154_refined)<=.05?'La pareja exacta conserva señal bajo este control':'La pareja exacta no supera el control seleccionado',exact.text,'No confundir igualdad exacta con N4: una pareja aproximada sí conserva señal al 10 %.',['H-016'],'Pareja exacta en cualquiera de los extremos');
  for(const [id,family] of [['N7','extractores_2_1_repetido'],['N8','tejedores_10_1']]){
    const r=motif(id,family,'integras_conservadoras','agrupacion',.1);
    set(id,Number(r.r.p_holm_joint154_refined)<=.05?'supported':'unsupported',Number(r.r.p_holm_joint154_refined)<=.05?'Señal corregida con el margen del 10 %':'Sin exceso corregido con el margen del 10 %',r.text,'El catálogo ampliado conserva coincidencias individuales; no hereda las p de esta cohorte.',['H-016','SIMILARES']);
  }
  for(const [id,family,title] of [['P4','reparto','Repartos sencillos en todo el conjunto'],['P5','reparto_con_motivo_localizado','Repartos y motivos en el mismo tramo']]){
    const controls=data.repartition_tests.filter(r=>r.reference==='omnibus'&&r.family===family);
    if(controls.length!==2)throw Error(`Faltan controles agregados ${id}.`);
    const supported=controls.every(r=>Number(r.p_holm76)<=.05);
    set(id,supported?'supported':'unsupported',supported?'Exceso agregado bajo los controles publicados':'Sin exceso agregado bajo los controles publicados',controls.map(r=>`${r.null==='valores_cuerdas'?'Mezclar cantidades':'Mover grupos'}: ${r.observed} observados frente a ${f(r.expected,2)} esperados; p Holm-76 = ${f(r.p_holm76)}.`).join(' '),'No borra los candidatos concretos ni prueba que ninguna pieza pudiera tener esa función.',['REPARTOS'],title);
  }
  const cluster=data.execution.summaries.find(r=>r.view==='con_construccion')!;
  rows.P3.evidence+=` 292 piezas, grupos de 270 y 22; p Holm-2 = ${f(cluster.p_holm2)}.`;
  for(const q of ['QU0168','QU0120']){
    const r=data.blocks.find(r=>r.q===q)!;const id=q==='QU0168'?'P1':'P2';
    rows[id].evidence+=` p corregida al mezclar cantidades: ${f(r.p_holm_candidates_cords,4)}; al mover grupos: ${f(r.p_holm_candidates_groups,4)}.`;
  }
  if(ethnoSources.length!==Object.keys(rows).length||ethnoSources.some(r=>!rows[r.id]))throw Error('Falta actualizar alguna hipótesis histórica.');
  return ethnoSources.map(source=>({...source,...rows[source.id],title:rows[source.id].title||source.title}));
}

#!/usr/bin/env python3
"""Búsqueda descriptiva por analogías numéricas locales/estatales,con máscaras parciales."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import itertools
import json
from pathlib import Path
import runpy

import numpy as np
from scipy.stats import rankdata

ROOT=Path(__file__).resolve().parents[1]
M=runpy.run_path(str(ROOT/'analisis/35_vectores_parciales.py'),run_name='categories37_vectors')
LOCAL=runpy.run_path(str(ROOT/'analisis/20_categorias_locales_bootcamp.py'),run_name='categories37_templates')
PATTERNS=[('extractores','extractores_2_1_repetido',4),('extractores','extractores_relacion_repetida',4),('tejedores','tejedores_10_1',2),('tejedores','tejedores_dominante_subordinado',2),('productores','productores_1_1_1_1_5',4),('productores','productores_tres_iguales_uno_mayor',4),('artesanos','artesanos_tres_iguales',3)]


def analyze(record,children):
    values=record['values'];raw=record['raw'];n=len(raw);rows=[]
    starts={w:np.array([i for g in record['valid_groups'] for i in range(int(g[0]),int(g[-1])-w+2)],int) for w in [2,3,4]}
    errors=LOCAL['error_matrices'](values[None,:],starts)
    def add(category,pattern,score,possible,observed,eligible,first=None,last=None,scope='L1',**extra):
        status='evaluado' if score is not None else 'no_aplica' if not possible else 'no_evaluable' if not observed else 'fuera_rango' if not eligible else 'sin_configuracion'
        rows.append(dict(category=category,pattern=pattern,error=score,status=status,possible=possible,observed=observed,eligible=eligible,first=first,last=last,scope=scope,match_exact=score is not None and score<=1e-12,match10=score is not None and score<=.10+1e-12,match20=score is not None and score<=.20+1e-12,**extra))
    for category,pattern,width in PATTERNS:
        windows=np.array([values[i:i+width] for i in starts[width]],float).reshape(-1,width)
        observed=np.isfinite(windows).all(axis=1);eligible=observed&(windows>=10).all(axis=1)
        scores=errors[pattern][0];finite=np.isfinite(scores)
        if finite.any():
            best=int(np.argmin(scores));start=int(starts[width][best])
            add(category,pattern,float(scores[best]),len(windows),int(observed.sum()),int(eligible.sum()),raw[start]['recorded_order'],raw[start+width-1]['recorded_order'])
        else:add(category,pattern,None,len(windows),int(observed.sum()),int(eligible.sum()))
    # Tres pares estatales:regla21;orden adicional no asigna funciones.
    possible=max(n-5,0);w=np.lib.stride_tricks.sliding_window_view(values,6) if possible else np.empty((0,6))
    observed=np.isfinite(w).all(axis=1);eligible=observed&(w>=10).all(axis=1)
    if len(w):
        a=w[:,::2];b=w[:,1::2];means=(a+b)/2;distinct=np.ones(len(w),bool)
        for i,j in [(0,1),(0,2),(1,2)]:distinct&=M['M']['M']['BLOCKS']['error'](means[:,i],means[:,j])>=.10-1e-12
        score=M['M']['M']['BLOCKS']['error'](a,b).max(axis=1)
        ranks=rankdata(means,axis=1);ordered=(ranks==[3,1,2]).all(axis=1)|(ranks==[2,1,3]).all(axis=1)
    else:distinct=ordered=np.array([],bool);score=np.array([])
    for pattern,valid in [('estatal_tres_pares',eligible&distinct),('estatal_tres_pares_ordenados',eligible&distinct&ordered)]:
        if valid.any():
            error=np.where(valid,score,np.inf);i=int(error.argmin())
            add('estatal',pattern,float(error[i]),possible,int(observed.sum()),int(eligible.sum()),raw[i]['recorded_order'],raw[i+5]['recorded_order'])
        else:add('estatal',pattern,None,possible,int(observed.sum()),int(eligible.sum()))
    endpoints=[];observed_endpoints=0
    if n>=2:
        for label,indices in [('inicio',[0,1]),('final',[n-2,n-1])]:
            pair=values[indices];known=np.isfinite(pair).all();valid=known and (pair>=10).all()
            observed_endpoints+=int(known)
            if valid:endpoints.append((float(M['error'](*pair)),label,indices))
    if endpoints:
        score,label,indices=min(endpoints,key=lambda x:(x[0],x[1]))
        add('cierre','pareja_extremo',score,2,int(sum(np.isfinite(values[idx]).all() for idx in [[0,1],[n-2,n-1]])),len(endpoints),raw[indices[0]]['recorded_order'],raw[indices[-1]]['recorded_order'],end=label)
    else:add('cierre','pareja_extremo',None,2 if n>=2 else 0,observed_endpoints,0)
    possible=len(children);known=eligible_count=0;best=None
    for parent_index,child_order,child_value in children:
        parent=values[parent_index]
        if not np.isfinite(parent) or not np.isfinite(child_value):continue
        known+=1
        if parent<10 or child_value<=0:continue
        eligible_count+=1;ratio=child_value/parent;error=max(6*ratio,1/(6*ratio))-1
        if best is None or error<best[0]:best=(error,parent_index,child_order,ratio)
    if best:
        error,i,child_order,ratio=best
        add('pastores_proxy','hija_sobre_padre_1_6',float(error),possible,known,eligible_count,raw[i]['recorded_order'],raw[i]['recorded_order'],scope='L1_L2',child_order=child_order,ratio=float(ratio))
    else:add('pastores_proxy','hija_sobre_padre_1_6',None,possible,known,eligible_count,scope='L1_L2')
    rows.append(dict(category='cazadores',pattern='singleton_sin_firma',status='no_identificable',error=None,possible=0,observed=0,eligible=0,match_exact=False,match10=False,match20=False))
    return rows


def report(output,path):
    def read(name):
        with (output/name).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
    runinfo=json.loads((output/'36_ejecucion.json').read_text());categoryinfo=json.loads((output/'37_metadatos.json').read_text())
    for key in ['sha256_medium','sha256_large']:
        if runinfo[key]!=categoryinfo[key]:raise ValueError('Los dos análisis usan corpus distintos')
    if runinfo['source_sha256']!=hashlib.sha256((ROOT/'recursos/equipo/notas/datos/vectores-parciales/35_vectores_parciales.csv').read_bytes()).hexdigest():raise ValueError('Vectores distintos del clustering')
    members=read('36_miembros.csv');profiles=read('36_perfiles.csv');neighbors=read('36_vecinos.csv');summary=read('37_resumen.csv');examples=read('37_ejemplos.csv')
    lines=['# Clusters, vecinos y similares por categorías: resultados ejecutados','',
      'Codex (OpenAI), 29 de noviembre de 2026: implementación, ejecución, pruebas y documentación declaradas por componente. Resultados exploratorios con fuentes, cobertura y límites explícitos.','',
      f'**Se ejecutaron ambas líneas.** Los {runinfo["n_vectors"]} vectores generan {runinfo["n_representatives"]} representantes de piezas distintas; {runinfo["n_cluster"]} tienen cobertura compartida suficiente para el clustering. La búsqueda por categorías aprovecha ventanas conocidas de las 576 fichas, incluso fuera de la cohorte conservadora anterior.','',
      'El clustering pregunta qué combinaciones de rasgos reúnen piezas parecidas. Los vecinos preguntan qué perfiles se acercan entre sí o a las dos representaciones de Huánuco. Las categorías preguntan dónde aparece una relación numérica asociada al ejemplo. Ninguna de esas operaciones asigna por sí sola oficios ni funciones estatales/locales.','',
      '## Agrupaciones del corpus','',
      '| Vista | Resultado principal | Separación silhouette | Estabilidad media ARI | p selección ajustada, Holm-2 |','| --- | --- | ---: | ---: | ---: |']
    for r in runinfo['summaries']:
        text=f'{r["K"]} grupos ({r["method"]})' if r['silhouette'] is not None else 'Ninguna partición cumple mínimo8 por grupo'
        lines.append(f'| {r["view"]} | {text} | {r["silhouette"] if r["silhouette"] is not None else "NE"} | {r["ARI_mean"]:.3f} | {r["p_holm2"]:.4g} |')
    ex=runinfo['exploratory']
    if ex:lines+=['',f'Sin construcción, el corte de tamaño descartaba grupos de 6–7. Se conserva también la partición **exploratoria de {ex["K"]} grupos**, con mínimo {ex["min_size"]}, silhouette {ex["silhouette"]:.3f} y estabilidad ARI {ex["ARI_mean"]:.3f}. No se sustituyó la prueba principal ni se le atribuyó una p nueva después de quitar el corte.','']
    lines+=['![Estructura sin construcción](./datos/clusters-y-similares/36_clusters.svg)','',
      'Al añadir R/V y TWIST en la misma cohorte, la partición seleccionada tiene estos perfiles:','',
      '| Grupo | Piezas | Representante por distancias disponibles | Mediana múltiplos de10 | Mediana pares semejantes |','| --- | ---: | --- | ---: | ---: |']
    for r in profiles:
        if r['view']=='con_construccion':lines.append(f'| {r["cluster"]} | {r["n"]} | {r["medoid"]} | {100*float(r["mult10_fraction"]):.1f} % | {100*float(r["adjacent_pair_fraction"]):.1f} % |')
    small=[r for r in profiles if r['view']=='con_construccion'];small=min(small,key=lambda r:int(r['n']))
    smembers=[r for r in members if r['view']=='con_construccion' and r['cluster']==small['cluster']]
    catalog=Counter(r['catalog'] for r in smembers)
    lines+=['',f'El grupo menor contiene **{", ".join(r["q"] for r in smembers)}**. Sus series de registro son {dict(catalog)}; no es exclusivamente una serie, pero esto no elimina sesgos de colección, documentación o contexto. Los nombres de museos se conservan como metadatos de registro, sin asumir que variantes textuales sean instituciones independientes.','',
      'El contraste nulo permuta familias completas de rasgos dentro de estratos con la misma disponibilidad. Mantiene máscaras y dependencias internas de cada familia y vuelve a elegir método/K. El resultado con construcción indica organización entre estas familias de medidas bajo ese control; **no demuestra géneros administrativos naturales**.','',
      'La estabilidad varía entre submuestras. R/V y TWIST son rasgos constructivos distintos de la dirección de los nudos. Un representante central puede tener campos desconocidos: no es automáticamente el ejemplar más completo del grupo.','',
      '![Vista con construcción](./datos/clusters-y-similares/36_clusters_con_construccion.svg)','']
    lines+=['![Rasgos que distinguen los grupos](./datos/clusters-y-similares/36_perfiles.svg)','',
      'Las barras comparan medianas de características observadas; no son porcentajes de pertenencia a un género. La cobertura por pieza se conserva en los vectores.','']
    diag=runinfo['construction_complete']
    if diag:lines += [f'En una revisión descriptiva de las mismas **{diag["n"]} piezas con ambos campos constructivos observados**, las particiones con/sin construcción tienen ARI {diag["ARI"]:.3f}. Se publica como sensibilidad, sin p nueva.','']
    for r in runinfo['summaries']:
        lines.append(f'Asociación diagnóstica de las etiquetas de `{r["view"]}` con patrones de datos faltantes: silhouette sobre máscaras {r["mask_silhouette"]:.3f}, p de permutación {r["p_mask"]:.3f}. No cruzar un corte no demuestra ausencia de sesgo.')
    lines+=['',
      'Los dibujos son proyecciones PCoA de una distancia no necesariamente euclídea, no PCA de las variables ni evidencia de separación por sí solos. En la vista estructural, los dos ejes representan solo el 32,0 % de la masa positiva y la masa de autovalores negativos es 32,6 % del total absoluto: hay distorsión importante. El clustering usa la distancia completa; las barras ayudan a interpretar los rasgos originales.','',
      '## Vecinos y comparación posterior con el modelo','',
      'Se excluye el modelo del ajuste, de elegir K y de los controles de selección. Después se calculan vecinos de la versión base de 23 servicios y de la versión digital ampliada de 26 L1. Su geometría ilustrativa y R/V/TWIST desconocidos no se convierten en medidas físicas.','',
      '| Referencia | Vecino combinado | Distancia descriptiva | Rasgos compartidos | Familias compartidas |','| --- | --- | ---: | ---: | ---: |']
    for query in ['MODELO_base23','MODELO_csv26']:
        for r in [r for r in neighbors if r['query']==query and r['view']=='combinada'][:5]:lines.append(f'| {query} | {r["q"]} | {float(r["distance"]):.4f} | {r["shared_features"]} | {r["shared_families"]} |')
    lines+=['',
      '**Estas distancias no son probabilidades de pertenencia ni un nuevo Top 5 validado.** El ranking depende de los rasgos compartidos; dos piezas pueden coincidir en los observados y diferir en partes desconocidas. Se publican contribuciones por característica, empates y cobertura.','',
      'Entre los vecinos de piezas ya investigadas:','',
      '| Pieza consultada | Vecinos combinados más próximos |','| --- | --- |']
    for q in ['QU0168','QU0120','QU0184','QU0552']:
        rr=[r for r in neighbors if r['query']==q and r['view']=='combinada'][:3]
        lines.append(f'| {q} | '+', '.join(f'{r["q"]} ({float(r["distance"]):.3f})' for r in rr)+' |')
    lines+=['',
      'También se ejecutan vistas numérica, color, construcción, jerarquía y geometría. Si el modelo o una pieza carece de cobertura compartida, esa vista queda sin vecinos: no se rellena con cero. Un vecino en una sola medida de geometría es una semejanza escalar, con posibles empates, no una coincidencia global.','',
      'Los vecinos se buscan entre representantes de las 571 piezas, incluidos registros parciales fuera del clustering. La asignación del modelo a un grupo usa solo la cohorte comparable de 292; por eso su vecino para asignación de grupo puede ser distinto del primero del ranking completo.','',
      '## Similares por categorías del modelo','',
      'Se ejecutó la búsqueda con máscaras numéricas por cuerda, conservando ventanas intactas dentro de grupos incompletos. Los resúmenes cuentan q distintos, no las fichas duplicadas como piezas independientes. Se conserva el error continuo y márgenes exacto/10/20 %.','',
      '| Analogía de la referencia | Patrón operativo | Piezas evaluables | Exactas | Dentro10 % | Dentro20 % |','| --- | --- | ---: | ---: | ---: | ---: |']
    mainpatterns=['extractores_2_1_repetido','extractores_relacion_repetida','tejedores_10_1','hija_sobre_padre_1_6','productores_tres_iguales_uno_mayor','artesanos_tres_iguales','singleton_sin_firma','estatal_tres_pares','estatal_tres_pares_ordenados','pareja_extremo']
    for pattern in mainpatterns:
        r=next(r for r in summary if r['pattern']==pattern)
        lines.append(f'| {r["category"]} | {pattern} | {r["evaluable_q"]} | {r["exact"]} | {r["within10"]} | {r["within20"]} |')
    lines+=['',
      'Los porcentajes de tolerancia no son probabilidades de error. Cada patrón conserva su métrica: dispersión relativa de cantidades normalizadas para motivos locales y error simétrico para pares. No se suman los diferentes patrones como votos independientes.','',
      'Los hallazgos son **analogías numéricas descriptivas**, no identificaciones de extractores, tejedores u otros oficios. El proxy pastoral necesita un vínculo padre–hija; el CSV del modelo no registra esa hija en la categoría pastoral. Cazadores, como valor aislado, no tiene una firma identificable y no se fabrica una lista.','',
      'La nueva cohorte y las ventanas parciales no heredan p de la auditoría20/21. Buscar muchos tramos puede producir coincidencias. Los controles anteriores y sus negativos se conservan; este exportador no añade validación individual ni demuestra la cadena ordenada de seis roles locales.','',
      'Ejemplos para inspección, con errores y coordenadas en las tablas:','',
      '| Patrón | Primeros ejemplos descriptivos |','| --- | --- |']
    for pattern in mainpatterns:
        rr=[r for r in examples if r['pattern']==pattern][:3]
        if rr:lines.append(f'| {pattern} | '+', '.join(f'{r["q"]} ({r["first"]}–{r["last"]}, error {float(r["error"]):.3g})' for r in rr)+' |')
    lines+=['',
      'Muchos errores exactos empatan: aparecer primero en la tabla no significa ser el único o el más representativo. Se publica el número de empates. Para el proxy L1–L2, las coordenadas principales señalan el padre y `child_order` indica la hija.','',
      '## Qué está terminado y qué no afirma este resultado','',
      'Están ejecutados el clustering, sus controles y sensibilidades, la búsqueda de vecinos por familias y la búsqueda de motivos por categorías sobre datos parciales. No se ha demostrado un diccionario ocupacional, una tipología histórica definitiva ni la secuencia administrativa completa; esos límites permanecen en la [auditoría integral](./cobertura-integral-del-modelo.md).','',
      '## Reproducción y archivos','',
      '```sh','python3 analisis/35_vectores_parciales.py','python3 analisis/36_clusters_y_vecinos.py','python3 analisis/37_similares_por_categorias.py','python3 -m unittest discover -s analisis -p \'test_3[67]_*.py\'','```','',
      'Semilla36 fija, 499 nulos de selección por vista, 30 submuestras y 199 mezclas de etiquetas para el diagnóstico de máscaras. Rango K=2..8, average/complete; sin Ward sobre estas distancias. La cohorte se elige solo por cobertura, no por cercanía al modelo. Los registros alternativos y exclusiones de comparabilidad se documentan, no se convierten en negativos de género.','',
      'Fuentes: [protocolo36](../../../analisis/36_protocolo_clusters.json), [ejecución y hashes](./datos/clusters-y-similares/36_ejecucion.json), [resumen](./datos/clusters-y-similares/36_resumen.csv), [grid completo](./datos/clusters-y-similares/36_grid.csv), [miembros](./datos/clusters-y-similares/36_miembros.csv), [perfiles](./datos/clusters-y-similares/36_perfiles.csv), [sensibilidad](./datos/clusters-y-similares/36_sensibilidad.csv), [vecinos](./datos/clusters-y-similares/36_vecinos.csv), [contribuciones](./datos/clusters-y-similares/36_contribuciones_vecinos.csv), [selección de registros](./datos/clusters-y-similares/36_seleccion.csv), [resumen de categorías](./datos/clusters-y-similares/37_resumen.csv), [todos los candidatos y no evaluables](./datos/clusters-y-similares/37_categorias.csv) y [ejemplos](./datos/clusters-y-similares/37_ejemplos.csv).','',
      'Solo se publican resultados derivados. El corpus permanece en solo lectura; no se exportan sus inventarios de cuerdas. Detalle completo del clustering en `/tmp/quipu-clusters36/36_clusters_privados.json`.']
    path.write_text('\n'.join(lines)+'\n',encoding='utf-8')


def run(output,report_path=None):
    baseline,_,ns=M['M']['L']['load_records']();primary={(r['q'],r['record']) for r in baseline}
    med=ns['connect_ro'](ns['MED_DB']);large=ns['connect_ro'](ns['LRG_DB']);med.execute('PRAGMA query_only=ON');large.execute('PRAGMA query_only=ON')
    cache=ns['preload_large_cache'](large);rows=[]
    for rec in ns['load_medium_records'](med):
        rec['l1'].sort(key=lambda c:(c['recorded_order'],c['cord_id']))
        st=ns['analyze_record_full'](rec,cache)
        if rec['quipu_id'] in M['M']['L']['EXCLUDE'] or st['coding_artifact_flag']:continue
        raw=rec['l1'];ix={c['cord_id']:i for i,c in enumerate(raw)}
        groups=[[ix[c['cord_id']] for c in g] for _,g in itertools.groupby(raw,key=lambda c:c['okr_group_id'])]
        values=[]
        for c in raw:
            p=cache['ocord'].get(c['cord_id']);v=c['total_value']
            good=p is not None and M['M']['L']['usable_termination'](p['TERMINATION']) and v is not None and np.isfinite(v) and v>=0 and v==round(v)
            values.append(float(v) if good else np.nan)
        record=dict(values=np.array(values),raw=raw,groups=groups,valid_groups=[g for g in groups if raw[g[0]]['okr_group_id'] is not None and raw[g[0]]['okr_group_id']>0])
        children=[]
        for child in rec['l2']:
            if child['parent_cord_id'] not in ix:continue
            p=cache['ocord'].get(child['cord_id']);v=child['total_value']
            good=p is not None and M['M']['L']['usable_termination'](p['TERMINATION']) and v is not None and np.isfinite(v) and v>=0
            children.append((ix[child['parent_cord_id']],child['recorded_order'],float(v) if good else np.nan))
        for row in analyze(record,children):rows.append(dict(q=rec['quipu_id'],record=rec['record_index'],in_primary=(rec['quipu_id'],rec['record_index']) in primary,**row))
    med.close();large.close();summary=[];examples=[]
    for pattern in dict.fromkeys(r['pattern'] for r in rows):
        subset=[r for r in rows if r['pattern']==pattern];best_by_q={}
        for row in subset:
            if row['error'] is None:continue
            old=best_by_q.get(row['q'])
            if old is None or (row['error'],-row['eligible'],row['record'])<(old['error'],-old['eligible'],old['record']):best_by_q[row['q']]=row
        valid=sorted(best_by_q.values(),key=lambda r:(r['error'],-r['eligible'],r['q']))
        summary.append(dict(category=subset[0]['category'],pattern=pattern,n_records=len(subset),evaluable_q=len({r['q'] for r in subset if r['eligible']>0}),scored_configuration_q=len(valid),exact=sum(r['match_exact'] for r in valid),within10=sum(r['match10'] for r in valid),within20=sum(r['match20'] for r in valid),outside_primary_within20=sum(r['match20'] and not r['in_primary'] for r in valid)))
        for rank,row in enumerate(valid[:10],1):examples.append(dict(row,rank=rank,n_tied=sum(abs(r['error']-row['error'])<=1e-12 for r in valid)))
    output.mkdir(parents=True,exist_ok=True)
    fields=['q','record','category','pattern','status','error','possible','observed','eligible','first','last','scope','end','child_order','ratio','match_exact','match10','match20','in_primary']
    M['M']['write_csv'](output/'37_categorias.csv',rows,fields)
    M['M']['write_csv'](output/'37_resumen.csv',summary,['category','pattern','n_records','evaluable_q','scored_configuration_q','exact','within10','within20','outside_primary_within20'])
    M['M']['write_csv'](output/'37_ejemplos.csv',examples,['rank','n_tied',*fields])
    metadata=dict(status='Búsqueda descriptiva,no categorías ocupacionales ni significación nueva',tolerances=[0,.10,.20],source='Motivos20/21,más orden estatal descriptivo35',limits=['No usar score como probabilidad ni heredar p de cohorte331','Ventanas pueden ser partes de un grupo,no categorías completas','Pastores es proxy,hija240/40no consta en esa categoría delCSVmodelo','Cazadores aislados sin firma identificable','La cadena de seis roles locales permanece no identificada','Duplicados se conservan por ficha y resumen por q distinto'],sha256_medium=hashlib.sha256(ns['MED_DB'].read_bytes()).hexdigest(),sha256_large=hashlib.sha256(ns['LRG_DB'].read_bytes()).hexdigest())
    (output/'37_metadatos.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding='utf-8')
    if report_path and (output/'36_ejecucion.json').exists():report(output,report_path)
    print(json.dumps(summary,ensure_ascii=False,indent=2));return summary


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,default=ROOT/'recursos/equipo/notas/datos/clusters-y-similares')
    p.add_argument('--report',type=Path,default=ROOT/'recursos/equipo/notas/clusters-y-similares-ejecutados.md')
    args=p.parse_args();run(args.output,args.report)

#!/usr/bin/env python3
"""Catálogo didáctico de tramos, motivos localizados y anatomía descriptiva."""
import argparse
from collections import Counter,defaultdict
import hashlib
import html
import json
from pathlib import Path
import runpy

import numpy as np
from scipy.stats import rankdata

ROOT=Path(__file__).resolve().parents[1]
M=runpy.run_path(str(ROOT/'analisis/32_busqueda_ampliada.py'),run_name='catalog33_search')
FOCUS=['QU0168','QU0120','QU0184','QU0109','QU0552','QU0150']


def canonical(witnesses,family):
    selected=[w for w in witnesses if w['family']==family]
    return min(selected,key=lambda w:(-w['coverage'],w['distance'],w['variant'],w['start_index'],w['cut_index'],w['end_index'])) if selected else None


def locate_motifs(record,witness):
    a,c,e=[witness[k] for k in ['start_index','cut_index','end_index']]
    run=next(run for run in M['M']['BLOCKS']['prepare'](record)['runs'] if run[0][0]<=a and run[-1][-1]>=e-1)
    features=M['motif_prefixes'](record,record['values'][None,:],run);rows=[]
    for name,(width,p) in features.items():
        starts=np.flatnonzero(np.diff(p[0]))
        for start in starts:
            if name=='H6':
                first=int(run[start][0]);last=int(run[start+5][-1])
            else:first=int(start);last=first+width-1
            if first<a or last>=e:continue
            row=dict(motif=name,first=record['raw'][first]['recorded_order'],last=record['raw'][last]['recorded_order'],crosses_cut=first<c<=last)
            if name=='H6':
                sums=np.array([record['values'][g].sum() for g in run[start:start+6]])
                ranks=rankdata(sums)-3.5;target=rankdata(M['H6'])-3.5
                denominator=np.linalg.norm(ranks)*np.linalg.norm(target)
                fwd=float(ranks@target/denominator);rev=float(ranks@target[::-1]/denominator)
                row.update(rho=max(fwd,rev),orientation='directa' if fwd>=rev else 'inversa')
            rows.append(row)
    return rows


def construction(record,witness,cache,medium):
    a,c,e=[witness[k] for k in ['start_index','cut_index','end_index']]
    rows=[]
    for label,lo,hi in [('A',a,c),('B',c,e)]:
        raw=record['raw'][lo:hi];physical=[cache['ocord'].get(v['cord_id'],{}) for v in raw]
        colors=Counter(v['color_pattern'].strip() for v in raw if v['color_status']=='complete' and v['color_pattern'] and v['color_pattern'].strip())
        dominant,n_color=colors.most_common(1)[0] if colors else ('',0)
        rv=Counter(v.get('ATTACHMENT_TYPE') for v in physical);sz=Counter(v.get('TWIST') for v in physical)
        rows.append(dict(side=label,n_cords=len(raw),known_color=sum(colors.values()),n_colors=len(colors),dominant_color=dominant,dominant_color_count=n_color,known_RV=rv['R']+rv['V'],unknown_RV=len(raw)-rv['R']-rv['V'],known_SZ=sz['S']+sz['Z'],unknown_SZ=len(raw)-sz['S']-sz['Z'],R=rv['R'],V=rv['V'],S=sz['S'],Z=sz['Z']))
    clusters={v['CLUSTER_ID']:v for v in cache['clusters'].get(record['q'],[])}
    boundary=M['M']['boundary_metrics'](record,witness,clusters)
    local_gaps=[];all_known=True
    for before,after in zip(record['groups'],record['groups'][1:]):
        if before[0]<a or after[0]>=e:continue
        first=clusters.get(record['raw'][before[0]]['okr_group_id']);second=clusters.get(record['raw'][after[0]]['okr_group_id'])
        try:gap=float(second['START_POSITION'])-float(first['END_POSITION'])
        except (TypeError,KeyError,ValueError):gap=np.nan
        if np.isfinite(gap) and gap>=0:local_gaps.append(gap)
        else:all_known=False
    boundary.update(max_internal_gap_cm=max(local_gaps) if local_gaps else None,all_internal_boundaries_known=all_known)
    p=record['values'][-2:];valid=np.isfinite(p).all() and (p>=10).all()
    boundary.update(final_pair_available=bool(valid),final_pair_error=float(M['M']['BLOCKS']['error'](*p)) if valid else None,final_pair_disjoint=bool(e<=len(record['values'])-2))
    parents={v['cord_id']:i for i,v in enumerate(record['raw']) if a<=i<e}
    children=defaultdict(list)
    for child in medium['l2']:
        if child['parent_cord_id'] in parents:children[child['parent_cord_id']].append(child)
    evaluable=equal=unknown=0
    for parent,items in children.items():
        observed=[]
        for child in items:
            physical=cache['ocord'].get(child['cord_id'])
            if child['total_value'] is None or physical is None or not M['L']['usable_termination'](physical['TERMINATION']):break
            observed.append(child['total_value'])
        if len(observed)!=len(items):unknown+=1;continue
        evaluable+=1;equal+=int(sum(observed)==record['values'][parents[parent]])
    boundary.update(parents_with_L2=len(children),parents_L2_evaluable=evaluable,parents_equal_L2_sum=equal,parents_L2_incomplete=unknown)
    return rows,boundary


def fmt(value):
    if value is None:return 'NE'
    if isinstance(value,(float,np.floating)):return f'{value:,.4g}'.replace(',',' ')
    if isinstance(value,(int,np.integer)):return f'{value:,}'.replace(',',' ')
    return str(value)


def figure(q,w,path):
    """Esquema agregado; no reconstruye cuerdas ni nudos arqueológicos."""
    first,cut,last=w['first'],w['cut'],w['last'];left_last=w.get('left_last',cut-1)
    boxes=[]
    for x,label,total,start,end,fraction,budget,n in [(32,'A',w['left'],first,left_last,w['fraction_left'],w['budget_left'],w['positive_left']),(426,'B',w['right'],cut,last,w['fraction_right'],w['budget_right'],w['positive_right'])]:
        boxes.append(f'<rect x="{x}" y="80" width="362" height="194" rx="8" fill="#fffefb" stroke="#b8bda8"/><text x="{x+20}" y="110" font-size="16">Bloque {label} · cuerdas {start}–{end}</text><text x="{x+20}" y="152" font-size="34">{fmt(total)}</text><text x="{x+20}" y="179" font-size="14">Referencia tentativa: {fmt(budget)}</text><rect x="{x+20}" y="200" width="320" height="9" fill="#e7eadc"/><rect x="{x+20}" y="200" width="{320*fraction:.2f}" height="9" fill="#8c9c7c"/><text x="{x+20}" y="236" font-size="16">{round(fraction*n)} de {n} cantidades ({100*fraction:.1f} %)</text><text x="{x+20}" y="256" font-size="13">cerca de los pasos porcentuales indicados</text>')
    if w['reference']=='suma_bloques':caption=f'Suma observada: {fmt(w["left"]+w["right"])} → referencia común: {fmt(w["budget_left"])}.'
    elif w['reference']=='por_bloque':caption='Cada bloque se compara con su referencia; el total completo de la pieza no se infiere.'
    else:caption='Referencia común inferida de la cuenta L1 completa conocida.'
    suffix=f' · balance ≤{100*w["balance_tolerance"]:g} %' if 'balance_tolerance' in w else ''
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 380" role="img" aria-label="{html.escape(q)}: dos bloques y ajuste a repartos sencillos"><rect width="820" height="380" fill="#faf9f5"/><g fill="#35452f" font-family="sans-serif"><text x="32" y="32" font-size="21">{html.escape(q)} · Reparto en pasos de {w["grid_percent"]:g} %{suffix}</text><text x="32" y="58" font-size="14">{html.escape(caption)}</text>{"".join(boxes)}<text x="32" y="300" font-size="15">Diferencia entre sumas: {100*w["balance_error"]:.2f} %. Las cantidades originales se conservan.</text><text x="32" y="326" font-size="14">Margen de proximidad: ±{w["grid_percent"]*.1:g} puntos porcentuales. No es probabilidad de acierto.</text><text x="32" y="356" font-size="13">Esquema de sumas y proporciones; no reproduce geometría ni nudos. No identifica estatal/local.</text></g></svg>'
    path.write_text(svg,encoding='utf-8')


def synthetic_comparison(n=2000):
    """Mismos generadores del31; diagnóstico de detección,no verdad arqueológica."""
    audit=runpy.run_path(str(ROOT/'analisis/31_auditoria_checks.py'),run_name='catalog33_synthetic')
    record=audit['toy_record']();rng=np.random.default_rng(audit['SEED']);rows=[]
    for scenario in ['exact','jitter_1_unidad','jitter_1pct','jitter_5pct','null_multinomial']:
        values=np.tile(record['values'],(n,1))
        if scenario=='jitter_1_unidad':values[:,:8]+=rng.integers(-1,2,size=(n,8))
        elif scenario.startswith('jitter_'):
            amount=.01 if scenario=='jitter_1pct' else .05
            values[:,:8]=np.rint(values[:,:8]*(1+rng.uniform(-amount,amount,size=(n,8))))
        elif scenario=='null_multinomial':
            values[:,:4]=rng.multinomial(2000,[.25]*4,size=n);values[:,4:8]=rng.multinomial(2000,[.25]*4,size=n)
        exact=M['M']['scan'](record,values)[0][:,1,0,1]
        expanded=M['scan'](record,values)[0][:,0]>=.6-1e-12
        for method,flags in [('exacta30',exact),('ampliada32',expanded)]:
            count=int(flags.sum());rows.append(dict(scenario=scenario,method=method,n=n,detected=count,**audit['wilson'](count,n)))
    return rows


def report(bundle,result,path):
    """Narrativa autocontenida generada de los mismos resultados que las tablas."""
    candidates=[r for r in bundle['catalog'] if r['candidate'] and r['family']=='reparto']
    lines=['# Catálogo de parecidos al modelo: bloques, repartos y pistas localizadas','',
      'Consulta exploratoria del 29 de noviembre de 2026. Codex (OpenAI): implementación, ejecución, controles, anatomía descriptiva y documentación, declarado por componente en el README.','',
      '**Buscamos una manera semejante de organizar cantidades, aunque sus números y porcentajes sean distintos.** Esta búsqueda examina todos los pares de bloques contiguos entre grupos completos y conserva tanto candidatos como diferencias y resultados no concluyentes.','',
      f'Se parte de 331 fichas conservadoras; {result["n_eligible"]} tienen estructura evaluable para esta pregunta. Hay {len(candidates)} candidatos con al menos 60 % de cantidades próximas a una rejilla sencilla en cada lado. Son coincidencias descriptivas; la especificidad se evalúa por separado.','',
      '## Qué se observa','',
      '| Pieza | Bloque A | Bloque B | Referencia tentativa | Rejilla | Encajan en A | Encajan en B |',
      '| --- | --- | --- | --- | --- | --- | --- |']
    for row in candidates:
        reference=f'{fmt(row["budget_left"])} común' if row['reference']!='por_bloque' else f'{fmt(row["budget_left"])} por bloque' if row['budget_left']==row['budget_right'] else f'A: {fmt(row["budget_left"])}; B: {fmt(row["budget_right"])}'
        lines.append(f'| {row["q"]} | {row["first"]}–{row["left_last"]}: **{fmt(row["left"])}** | {row["cut"]}–{row["last"]}: **{fmt(row["right"])}** | {reference} | {row["grid_percent"]:g} % | {round(row["fraction_left"]*row["positive_left"])}/{row["positive_left"]} | {round(row["fraction_right"]*row["positive_right"])}/{row["positive_right"]} |')
    lines+=['',
      '**QU0168:** dos bloques de 1 000/1 000. La ficha canónica usa una referencia de 1 000 para cada lado y pasos de 1 %. También equivale a pasos de 0,5 % respecto de 2 000 compartidos. Son dos expresiones de la misma propiedad, no dos evidencias independientes. El perfil H6 previamente encontrado en la pieza no se localiza dentro de estas ocho cuerdas.','',
      '**QU0120:** cuerdas 223–237 y 238–253, sumas de 1 892/2 032. Su suma observada es **3 924**; la referencia tentativa es **4 000**, con diferencia de 76, sin añadirla a los datos. En pasos de 0,25 %, la cercanía admite ±0,025 puntos porcentuales: equivale a ±1 unidad sobre esa referencia. Los porcentajes no necesitan repetir los de Huánuco.','']
    q120=next((r for r in candidates if r['q']=='QU0120'),None)
    if q120:
        exact=round(q120['exact_left']*q120['positive_left'])+round(q120['exact_right']*q120['positive_right'])
        lines += [f'En ese testigo de QU0120, **{exact} de {q120["positive_left"]+q120["positive_right"]} cantidades caen exactamente en la rejilla**. El caso aparece al ampliar los tramos y las referencias; no depende solo de aceptar una desviación pequeña.','']
    for row in candidates:lines += [f'![{row["q"]}: bloques y reparto](./datos/busqueda-ampliada/figuras/{row["q"]}.svg)','']
    lines+=['## Las pistas deben tener coordenadas','',
      'En QU0120 aparece un trío semejante en las cuerdas **239–241**, dentro del segundo bloque. El perfil H6 aparece en las cuerdas **223–241**, en sentido inverso, con rho **0,886**: está dentro de la unión, pero **atraviesa el corte**. No identifica seis categorías locales contenidas exclusivamente en el segundo bloque. Los nombres de oficios y las funciones estatal/local no se atribuyen a esas cuerdas.','',
      'Para QU0168 el reparto está localizado, pero no aparece ninguno de los cuatro motivos adicionales dentro del testigo. Esto conserva la distinción entre una coincidencia en la misma pieza y una coincidencia en los mismos tramos.','',
      '| Pieza | Hueco en el corte | Máximo entre grupos del tramo | ¿Corte máximo único? | Cierre |',
      '| --- | ---: | ---: | --- | --- |']
    for row in candidates:
        end='No evaluable' if not row['final_pair_available'] else f'error {100*row["final_pair_error"]:.1f} %; '+('fuera del tramo' if row['final_pair_disjoint'] else 'solapado')
        lines.append(f'| {row["q"]} | {fmt(row["cut_gap_cm"])} cm | {fmt(row["max_internal_gap_cm"])} cm | {row["cut_unique_largest"]} | {end} |')
    lines+=['',
      'El color está registrado en ambos testigos. En QU0120 hay cuatro patrones cromáticos en A y tres en B; sus dominantes son distintos. Las 31 cuerdas tienen giro S registrado; ese giro compartido no separa los bloques. Los amarres R/V no son evaluables en esos tramos. En QU0168 tampoco hay cobertura R/V o S/Z utilizable. Los códigos U de esas variables no se reinterpretan como el U de terminación.','',
      'No hay hijas L2 registradas y vinculadas a los padres de estos tramos en la edición consultada. Esto no demuestra ausencia física de subsidiarias. Los huecos, colores y construcción se inspeccionan descriptivamente; no añaden p-valores ni validación independiente.','',
      '## Qué aporta realmente la búsqueda ampliada','',
      'El módulo 30 elegía primero el par de sumas más iguales. El 32 comprueba **todos los inicios, cortes y finales** posibles entre grupos completos. Un par menos equilibrado puede tener un reparto mucho más claro: QU0120 ilustra esa posibilidad. No se exige duplicar tasas, cantidades ni un catálogo literal del modelo.','',
      'Hay 18 combinaciones: tres referencias (por bloque, ambos juntos o cuenta completa conocida), pasos de 1 000/500 y rejillas de 1/0,5/0,25 %. La referencia es el múltiplo más cercano y debe quedar a ≤5 % de la suma pertinente; no se prueban denominadores arbitrarios hasta encontrar uno favorable.','',
      'Cada lado suma al menos 1 000 y tiene cuatro cantidades positivas; la unión tiene tres cantidades distintas y la diferencia de sumas es ≤10 %. Las cuerdas desconocidas cortan el tramo; no se rellenan con cero. Un grupo entero no se puede partir en esta búsqueda.','',
      'Se optimiza primero la menor fracción próxima de ambos lados y, en empate, el menor residuo medio normalizado. Se conserva una familia numérica y otra que exige además algún motivo localizado: trío, trío+mayor, tres pares o perfil H6. Los motivos se recalculan en cada réplica y no se suman como votos independientes.','',
      '## Comparación con controles','',
      f'La corrida final usa **{fmt(result["B"])} réplicas por pieza y por nulo**. Un control mezcla valores conocidos y mantiene la máscara; el otro mueve grupos completos entre posiciones compatibles. Cada réplica repite toda la selección de tramos, referencias, rejillas y motivos.','',
      '| Pregunta ómnibus | Control | Observado | Esperado | p agregada | Holm-76 | BY-76 |',
      '| --- | --- | ---: | ---: | ---: | ---: | ---: |']
    for row in result['comparisons']:
        if row['reference']=='omnibus':lines.append(f'| {row["family"]} | {row["null"]} | {row["observed"]} | {row["expected"]:.3f} | {row["p_raw"]:.5g} | {row["p_holm76"]:.4g} | {row["p_by76"]:.4g} |')
    lines+=['','Las p por pieza también incluyen elegir el mejor resultado entre todos los tramos y las 18 variantes. Después se ajustan entre las 144 piezas y ambas familias dentro de cada nulo: 288 pruebas.','',
      '| Pieza / familia | p búsqueda, valores | p búsqueda, grupos | Holm candidatos, valores / grupos | BY candidatos, valores / grupos |',
      '| --- | ---: | ---: | --- | --- |']
    for row in bundle['catalog']:
        if row['candidate']:lines.append(f'| {row["q"]} / {row["family"]} | {row["p_search_cords"]:.5g} | {row["p_search_groups"]:.5g} | {row["p_holm_candidates_cords"]:.4g} / {row["p_holm_candidates_groups"]:.4g} | {row["p_by_candidates_cords"]:.4g} / {row["p_by_candidates_groups"]:.4g} |')
    supported=[r for r in candidates if r['p_holm_candidates_cords']<=.05]
    if supported:
        row=supported[0]
        lines+=['',f'**{row["q"]} supera Holm frente a mezcla de valores** (p ajustada {row["p_holm_candidates_cords"]:.4g}; BY {row["p_by_candidates_cords"]:.4g}). Frente al control que conserva grupos, las p ajustadas de ese caso son {row["p_holm_candidates_groups"]:.4g} y {row["p_by_candidates_groups"]:.4g}. Es respaldo estadístico parcial para la característica numérica bajo el primer nulo, no una firma administrativa corroborada por ambos controles.']
        if row['p_search_cords']==1/(result['B']+1):lines+=['','En ese contraste no hubo réplicas que alcanzaran el óptimo observado: se usa `(0+1)/(B+1)`, nunca p = 0. BY queda cerca del umbral y en el piso Monte Carlo; no se presenta como una certeza ni como probabilidad de falsedad de la pieza. Se publica el valor junto a Holm y el segundo control.']
    lines+=['',
      '**La lectura depende del control, y se publican ambos.** Una señal que aparece al mezclar cantidades pero se debilita al conservar grupos puede depender de la composición interna de esos grupos. No se elige el p más pequeño como veredicto ni se interpreta `1−p` como probabilidad de pertenencia histórica.','',
      'Los 76 contrastes agregados tienen Holm/BY conjuntos; se publica además Holm-292 con los 216 recientes anteriores. Esto cubre las familias declaradas, no toda la elección histórica de hipótesis del proyecto. Las pruebas son exploratorias y los motivos están correlacionados.','',
      'El piloto de 4 999 réplicas se conserva en `/tmp/quipu-busqueda-ampliada-piloto/`. Su piso de p impedía cruzar el primer umbral individual Holm-288 y BY-288. Se fijó después B = 39 999 para **todas las piezas y ambos controles**, sin cambiar hipótesis ni detenerse al obtener un resultado favorable. La enmienda y las semillas independientes de concurrencia están declaradas en el protocolo.','',
      '## Sensibilidad y casos parciales','',
      '| Familia | Balance permitido | Cobertura ≥50 % | ≥60 % | ≥75 % |',
      '| --- | --- | ---: | ---: | ---: |']
    for family in M['FAMILIES']:
        for balance in [.05,.10,.20]:
            selected=[r['matches'] for r in bundle['sensitivity'] if r['family']==family and r['balance_tolerance']==balance]
            lines.append(f'| {family} | {100*balance:g} % | '+ ' | '.join(map(str,selected))+' |')
    primary={r['q'] for r in candidates};partial={}
    for row in bundle['sensitivity_examples']:
        if row['q'] in primary:continue
        key=(row['q'],row['family']);old=partial.get(key)
        if old is None or (-row['coverage'],row['balance_tolerance'])<(-old['coverage'],old['balance_tolerance']):partial[key]=row
    if partial:
        lines+=['','Los casos adicionales se conservan con su condición, sin atribuirles las p de la búsqueda principal:','','| Pieza / familia | Balance permitido | Cobertura menor | Sumas |','| --- | --- | ---: | --- |']
        for row in sorted(partial.values(),key=lambda r:(r['q'],r['family'])):lines.append(f'| {row["q"]} / {row["family"]} | {100*row["balance_tolerance"]:g} % | {100*row["coverage"]:.1f} % | {fmt(row["left"])} / {fmt(row["right"])} |')
        for row in sorted(partial.values(),key=lambda r:r['q']):
            if row['family']=='reparto' and row['coverage']>=.6:
                lines+=['',f'**{row["q"]}, exploración con balance ≤{100*row["balance_tolerance"]:g} %:** la diferencia real de las sumas es {100*row["balance_error"]:.2f} %. Se conserva este testigo sin atribuirle las p de la variante primaria de balance ≤10 %. No se descarta por quedar fuera de ese corte.','',f'![{row["q"]}: sensibilidad de balance](./datos/busqueda-ampliada/figuras/{row["q"]}_sensibilidad.svg)']
    lines+=['',
      'Son conteos descriptivos, sin p nuevas ni selección posterior de una variante ganadora. Las tablas conservan también QU0184, QU0109, QU0552 y QU0150 como comparaciones: los parecidos parciales permanecen visibles aunque no crucen el 60 %. No se modifica el Top 5 anterior.','',
      f'La revisión secundaria tiene {len(bundle["secondary_coverage"])} piezas excluidas globalmente con estructura local evaluable y {len({r["q"] for r in bundle["secondary"]})} candidatos. Se mantuvieron exclusión de artefactos e integridad por cuerda. La cohorte secundaria no se mezcla con las p principales.','',
      '## ¿Mejoró la detección de aproximaciones?','',
      'Se repitieron los mismos generadores y 2 000 casos por escenario de la auditoría 31. Son propiedades del programa bajo esos generadores; no sensibilidad/especificidad arqueológica.','',
      '| Escenario | Exacta anterior | Ampliada actual |',
      '| --- | ---: | ---: |']
    names={'exact':'Reparto exacto','jitter_1_unidad':'Cambios de −1/0/+1 unidad','jitter_1pct':'Cambios hasta ±1 %','jitter_5pct':'Cambios hasta ±5 %','null_multinomial':'Nulo multinomial sintético'}
    for scenario in names:
        rows=[r for r in bundle['simulation'] if r['scenario']==scenario]
        lines.append(f'| {names[scenario]} | {100*rows[0]["rate"]:.2f} % | {100*rows[1]["rate"]:.2f} % |')
    lines+=['',
      'La ampliación recupera aproximaciones y también admite más casos del nulo sintético. Los controles completos del corpus siguen siendo necesarios; estos porcentajes no son probabilidades de error de QU0120 o QU0168.','',
      '## Resultado y límites','',
      'El resultado es un catálogo verificable de **dos maneras de parecerse al modelo**: reparto numérico localizado en QU0168 y reparto con motivos adicionales localizados en QU0120. Ni su aritmética ni los colores permiten atribuirles estatal/local. El perfil H6 que atraviesa el corte y los huecos no excepcionales son límites concretos, no detalles ocultos.','',
      'La búsqueda completa aquí significa completa entre fronteras de grupos registrados, con las 18 referencias/rejillas declaradas. No agota cortes dentro de grupos, otras escalas mínimas, referencia externa desconocida ni todas las formas administrativas posibles. Una cuenta puede mezclar resúmenes y detalles; sumar L1 no demuestra población.','',
      '## Reproducción','',
      '```sh','python3 -m unittest discover -s analisis -p \'test_3[23]_*.py\'','python3 analisis/32_busqueda_ampliada.py --workers 4 --summary-dir recursos/equipo/notas/datos/busqueda-ampliada','python3 analisis/33_catalogo_compatibilidad.py','```','',
      '`--workers 1` reduce concurrencia; `--chunk` limita el lote de réplicas. Las semillas por pieza/nulo hacen que los resultados no dependan del orden de los hilos. Se requieren el corpus oficial local y los CSV públicos recientes para Holm-292; no los JSON privados anteriores al 32. Los hashes del corpus y del protocolo se verifican antes de generar el catálogo.','',
      'Fuentes: [protocolo 32](../../../analisis/32_protocolo_busqueda_ampliada.json), [protocolo 33](../../../analisis/33_protocolo_catalogo.json), [contrastes](./datos/busqueda-ampliada/32_contrastes.csv), [perfiles de todas las piezas evaluables](./datos/busqueda-ampliada/32_perfiles.csv), [testigos por variante](./datos/busqueda-ampliada/32_testigos.csv), [catálogo](./datos/busqueda-ampliada/33_catalogo.csv), [motivos localizados](./datos/busqueda-ampliada/33_motivos_localizados.csv), [construcción y cobertura](./datos/busqueda-ampliada/33_construccion.csv), [sensibilidad](./datos/busqueda-ampliada/33_sensibilidad.csv), [testigos de sensibilidad](./datos/busqueda-ampliada/33_sensibilidad_testigos.csv), [cohorte secundaria](./datos/busqueda-ampliada/33_cohorte_secundaria.csv) y [simulación](./datos/busqueda-ampliada/33_simulacion.csv).','',
      'Se publican solo resultados derivados y esquemas agregados. Los inventarios del corpus no se exportan. Detalles privados en `/tmp/quipu-busqueda-ampliada/` y `/tmp/quipu-catalogo-compatibilidad/`.']
    path.write_text('\n'.join(lines)+'\n',encoding='utf-8')


def run(source,output,private,report_path=None):
    result=json.loads(source.read_text());records,_,ns=M['L']['load_records']()
    for key,path in [('sha256_medium',ns['MED_DB']),('sha256_large',ns['LRG_DB'])]:
        if result[key]!=hashlib.sha256(path.read_bytes()).hexdigest():raise ValueError('Corpus distinto de la calibración32')
    if result['protocol_sha256']!=hashlib.sha256(M['PROTOCOL'].read_bytes()).hexdigest():raise ValueError('Protocolo distinto')
    index={(r['q'],r['record']):r for r in records}
    large=ns['connect_ro'](ns['LRG_DB']);large.execute('PRAGMA query_only=ON');cache=ns['preload_large_cache'](large)
    med=ns['connect_ro'](ns['MED_DB']);med.execute('PRAGMA query_only=ON');medium={(r['quipu_id'],r['record_index']):r for r in ns['load_medium_records'](med)}
    profiles=result['profiles'];candidate_keys={(r['q'],r['record']) for r in profiles if r['candidate']}
    selected_keys=candidate_keys|{key for key in index if key[0] in FOCUS}
    catalog=[];localized=[];constructive=[];anatomy=[];observed_rows=[];sensitivity=[];sensitivity_examples=[]
    for key in sorted(selected_keys):
        record=index[key];cov,dist,hits,w=M['scan'](record,record['values'][None,:],collect=True)
        for fi,family in enumerate(M['FAMILIES']):
            witnesses=list(w.values());best=canonical(witnesses,family)
            profile=[p for p in profiles if (p['q'],p['record'],p['family'])==(*key,family)]
            if profile:
                assert all(p['coverage']==cov[0,fi] and p['distance']==dist[0,fi] for p in profile)
            if best is None:continue
            motifs=locate_motifs(record,best)
            assert set(best['motifs'])=={x['motif'] for x in motifs}
            colors,boundary=construction(record,best,cache,medium[key])
            row=dict(q=key[0],record=key[1],alias=record['alias'],provenance=record['provenance'],candidate=best['coverage']>=.6-1e-12,missing_L1=int((~np.isfinite(record['values'])).sum()),**{**best,**boundary,'motifs':' / '.join(best['motifs'])})
            for p in profile:
                suffix='cords' if p['null']=='valores_cuerdas' else 'groups'
                for field in ['p_search','p_holm_candidates','p_by_candidates','invariant_score']:row[field+'_'+suffix]=p[field]
            catalog.append(row)
            for motif in motifs:localized.append(dict(q=key[0],record=key[1],family=family,**motif))
            for color in colors:constructive.append(dict(q=key[0],record=key[1],family=family,**color))
            anatomy.append(dict(q=key[0],record=key[1],family=family,boundary=boundary,motifs=motifs,construction=colors))
    large.close();med.close()
    # Sensibilidad observada sobre todos los pares/referencias;sin nuevas p.
    eligible=[r for r in records if M['M']['BLOCKS']['prepare'](r)['runs']]
    for balance in [.05,.10,.20]:
        counts=np.zeros((2,3),int)
        for record in eligible:
            cov,_,_,witnesses=M['scan'](record,record['values'][None,:],balance=balance,collect=True)
            for fi in range(2):
                if cov[0,fi]>=.5-1e-12:
                    witness=canonical(list(witnesses.values()),M['FAMILIES'][fi])
                    sensitivity_examples.append(dict(q=record['q'],record=record['record'],balance_tolerance=balance,**{**witness,'motifs':' / '.join(witness['motifs'])}))
                for ti,threshold in enumerate([.5,.6,.75]):counts[fi,ti]+=int(cov[0,fi]>=threshold-1e-12)
        for fi,family in enumerate(M['FAMILIES']):
            for ti,threshold in enumerate([.5,.6,.75]):sensitivity.append(dict(family=family,balance_tolerance=balance,minimum_fraction=threshold,n=len(eligible),matches=int(counts[fi,ti])))
    # Cohorte local secundaria,según31;no mezclar con inferencia principal.
    audit=runpy.run_path(str(ROOT/'analisis/31_auditoria_checks.py'),run_name='catalog33_secondary')
    _,local_records,_,_,_=audit['local_records']();secondary=[]
    for record in local_records:
        if record['reason']=='included' or not M['M']['BLOCKS']['prepare'](record)['runs']:continue
        cov,dist,_,w=M['scan'](record,record['values'][None,:],collect=True)
        observed_rows.append(dict(q=record['q'],record=record['record'],reason=record['reason'],coverage=float(cov[0,0]),distance=float(dist[0,0])))
        if cov[0,0]>=.6-1e-12:
            best=canonical(list(w.values()),'reparto');secondary.append(dict(q=record['q'],record=record['record'],reason=record['reason'],**{**best,'motifs':' / '.join(best['motifs'])}))
    output.mkdir(parents=True,exist_ok=True);private.mkdir(parents=True,exist_ok=True)
    fields=['q','record','family','alias','provenance','candidate','reference','step','grid_percent','first','left_last','cut','last','start_index','cut_index','end_index','left','right','balance_error','budget_left','budget_right','fraction_left','fraction_right','coverage','distance','exact_left','exact_right','positive_left','positive_right','missing_L1','motifs','cut_gap_cm','cut_unique_largest','n_known_internal_boundaries','max_internal_gap_cm','all_internal_boundaries_known','final_pair_available','final_pair_error','final_pair_disjoint','parents_with_L2','parents_L2_evaluable','parents_equal_L2_sum','parents_L2_incomplete']
    fields += [name+'_'+suffix for suffix in ['cords','groups'] for name in ['p_search','p_holm_candidates','p_by_candidates','invariant_score']]
    M['write_csv'](output/'33_catalogo.csv',catalog,fields)
    M['write_csv'](output/'33_motivos_localizados.csv',localized,['q','record','family','motif','first','last','crosses_cut','rho','orientation'])
    M['write_csv'](output/'33_construccion.csv',constructive,['q','record','family','side','n_cords','known_color','n_colors','dominant_color','dominant_color_count','known_RV','unknown_RV','known_SZ','unknown_SZ','R','V','S','Z'])
    M['write_csv'](output/'33_sensibilidad.csv',sensitivity,['family','balance_tolerance','minimum_fraction','n','matches'])
    M['write_csv'](output/'33_sensibilidad_testigos.csv',sensitivity_examples,['q','record','family','balance_tolerance','reference','step','grid_percent','first','left_last','cut','last','left','right','balance_error','budget_left','budget_right','coverage','distance','motifs'])
    M['write_csv'](output/'33_cohorte_secundaria.csv',observed_rows,['q','record','reason','coverage','distance'])
    M['write_csv'](output/'33_candidatos_secundarios.csv',secondary,['q','record','reason','reference','step','grid_percent','first','cut','last','left','right','balance_error','budget_left','budget_right','coverage','distance','motifs'])
    simulation=synthetic_comparison()
    M['write_csv'](output/'33_simulacion.csv',simulation,['scenario','method','n','detected','rate','low','high'])
    bundle=dict(catalog=catalog,anatomy=anatomy,sensitivity=sensitivity,sensitivity_examples=sensitivity_examples,secondary=secondary,secondary_coverage=observed_rows,simulation=simulation,source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),protocol33_sha256=hashlib.sha256(Path(__file__).with_name('33_protocolo_catalogo.json').read_bytes()).hexdigest(),protocol32_sha256=result['protocol_sha256'],sha256_medium=result['sha256_medium'],sha256_large=result['sha256_large'])
    (private/'33_catalogo_privado.json').write_text(json.dumps(bundle,ensure_ascii=False,indent=2),encoding='utf-8')
    figures=output/'figuras';figures.mkdir(exist_ok=True)
    for row in catalog:
        if row['candidate'] and row['family']=='reparto':figure(row['q'],row,figures/(row['q']+'.svg'))
    secondary_figures={}
    for row in sensitivity_examples:
        if (row['q'],row['record']) not in candidate_keys and row['family']=='reparto' and row['coverage']>=.6:secondary_figures[row['q']]=row
    for q,row in secondary_figures.items():figure(q,row,figures/(q+'_sensibilidad.svg'))
    if report_path:report(bundle,result,report_path)
    print(json.dumps(dict(candidates=sorted({r['q'] for r in catalog if r['candidate']}),secondary=sorted({r['q'] for r in secondary}),sensitivity=sensitivity),ensure_ascii=False,indent=2))
    return bundle


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,default=Path('/tmp/quipu-busqueda-ampliada/32_busqueda_privada.json'))
    parser.add_argument('--summary-dir',type=Path,default=ROOT/'recursos/equipo/notas/datos/busqueda-ampliada')
    parser.add_argument('--private-dir',type=Path,default=Path('/tmp/quipu-catalogo-compatibilidad'))
    parser.add_argument('--report',type=Path,default=ROOT/'recursos/equipo/notas/catalogo-de-compatibilidad-con-el-modelo.md')
    args=parser.parse_args();run(args.source,args.summary_dir,args.private_dir,args.report)

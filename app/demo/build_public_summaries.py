"""Exporta solo resultados agregados de las vistas antiguas, nunca inventarios.

La presentación pública no necesita montar ni consultar el corpus oficial.
"""
import hashlib
import json
from pathlib import Path
from server import DATA, ROOT, research, network_examples

OUT=ROOT/'recursos/equipo/notas/datos/presentacion-publica'


def summarize_group(group):
    return {key: group[key] for key in ('key','total','known','missing')} | {
        'cord_count':len(group['cords']), 'cords':[]}


def summarize_research(original):
    return {key:original[key] for key in ('count','reference_cords')} | {
        'summary_only':True,
        'source':'Resumen derivado de H-001; sin inventarios de cuerdas',
        'reference':[summarize_group(g) for g in original['reference']],
        'matches':[{key:q[key] for key in ('quipu_id','alias','provenance','museum','record','reversed','coverage','score')} |
                   {'groups':[summarize_group(g) for g in q['groups']]} for q in original['matches']]}


def summarize_network(examples):
    return [{key:r[key] for key in ('target','group','cord','total','value')} |
            {'summary_only':True,'cord_count':len(r['values']),'values':[]} for r in examples]


def build():
    OUT.mkdir(parents=True,exist_ok=True)
    results={'research.json':summarize_research(research()),'network.json':summarize_network(network_examples())}
    for name,result in results.items():
        (OUT/name).write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    metadata={'source':'H-001 y cuatro correspondencias seleccionadas de H-012',
              'limits':'Totales y conteos derivados; sin valores, colores ni IDs de las cuerdas individuales.',
              'sha256_medium':hashlib.sha256((DATA/'medium/quipus.sqlite').read_bytes()).hexdigest(),
              'sha256_model':hashlib.sha256((DATA/'modelo-huanuco/cords.csv').read_bytes()).hexdigest()}
    (OUT/'metadata.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2)+'\n')
    print(f"Resúmenes públicos: {results['research.json']['count']} perfiles y {len(results['network.json'])} relaciones; sin inventarios.")


if __name__=='__main__':build()

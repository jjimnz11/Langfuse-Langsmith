"""Resume el CSV revisado sin confundir pendientes con errores."""
import csv
import statistics
import sys
from pathlib import Path

def summarize(path):
    with path.open() as f: rows=list(csv.DictReader(f))
    if len(rows)!=20 or len({(r['case_id'],r['prompt_version']) for r in rows})!=20:
        raise ValueError('Se requiere un lote completo de 20 pares caso/versión únicos')
    for r in rows:
        if r['quality'] not in ('','0','1'): raise ValueError('quality debe ser vacío, 0 o 1')
        if r['quality'] and not r['quality_reason'].strip(): raise ValueError('Falta motivo de revisión')
    lines=['# Comparación revisada','', '| Prompt | Revisados | Aciertos | Latencia media s | Turnos con errores | Tokens ausentes | Costes ausentes |', '|---|---:|---:|---:|---:|---:|---:|']
    for version in ['v1','v2']:
        group=[r for r in rows if r['prompt_version']==version]
        if len(group)!=10: raise ValueError('Se esperan 10 resultados de cada versión')
        rated=[r for r in group if r['quality']!='']
        mean=statistics.mean(float(r['duration_s']) for r in group)
        lines.append(f"| {version} | {len(rated)}/10 | {sum(r['quality']=='1' for r in rated)}/{len(rated)} | {mean:.3f} | {sum(r['errors']!='[]' for r in group)} | {sum(not r['total_tokens'] for r in group)} | {sum(not r['cost_usd'] for r in group)} |")
    lines+=['','Aciertos usa únicamente casos revisados. Coste ausente no equivale a cero. La latencia corresponde a este lote; no demuestra significación estadística.']
    out=path.with_name('resumen.md'); out.write_text('\n'.join(lines)+'\n'); return out

if __name__=='__main__': print(summarize(Path(sys.argv[1])))

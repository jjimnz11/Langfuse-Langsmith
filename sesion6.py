"""Chat, prompts y experimentos de la sesión 6."""
import argparse
import csv
import json
import os
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langgraph.checkpoint.sqlite import SqliteSaver
from grafo import crear_grafo, crear_modelo
from gestor_prompts import register_prompts, resolve_prompt, sha
from herramientas import ESCENARIO
from observabilidad import Metricas
from privacy import redact
from telemetry import Telemetry

ROOT = Path(__file__).resolve().parent


def run_turn(model, telemetry, *, question, thread, version='v2', source='local', scenario='normal', db=None):
    template, meta = resolve_prompt(version, source, telemetry)
    text = template.format_messages(messages=[])[0].content
    metrics = Metricas()
    db = db or ROOT / 'datos/sesion6.sqlite'
    db.parent.mkdir(parents=True, exist_ok=True)
    token = ESCENARIO.set(scenario)
    query = str(uuid.uuid4())
    try:
        with SqliteSaver.from_conn_string(str(db)) as saver:
            graph = crear_grafo(model, checkpointer=saver, prompt=text)
            with telemetry.turn(thread_id=thread, model_id=os.getenv('MODEL_ID', 'llama3.1'),
                                prompt_meta=meta, scenario=scenario, query_id=query) as config:
                config['callbacks'].append(metrics)
                started = time.perf_counter()
                result = graph.invoke({'messages': [HumanMessage(content=question)]}, config)
                duration = time.perf_counter() - started  # excluye flush y descarga del prompt
        totals = metrics.totals()
        record = dict(timestamp=datetime.now(timezone.utc).isoformat(), query_id=query,
                      thread_id=thread, question=question, answer=result['messages'][-1].content,
                      model=os.getenv('MODEL_ID', 'llama3.1'), temperature=0, scenario=scenario,
                      **meta, duration_s=round(duration, 4), tool_count=result['tool_count'],
                      errors=result['errors'], route=result['ruta'], model_calls=metrics.model_calls,
                      **totals, steps=metrics.steps, quality=None, quality_reason='',
                      cost_usd=None, cost_method='unavailable_local_model',
                      langsmith_run_id=query if telemetry.ls else None,
                      langfuse_trace_id=getattr(telemetry.handler, 'last_trace_id', None))
        # Un coste ausente no se convierte en cero. Tarifa opcional declarada por el usuario.
        prices = [os.getenv('INPUT_USD_PER_MILLION'), os.getenv('OUTPUT_USD_PER_MILLION')]
        if all(p is not None and p.strip() for p in prices) and totals['total_tokens'] is not None:
            pi, po = map(float, prices)
            if pi < 0 or po < 0:
                raise ValueError('Las tarifas no pueden ser negativas')
            record['cost_usd'] = (totals['input_tokens'] * pi + totals['output_tokens'] * po) / 1e6
            record['cost_method'] = 'configured_estimate'
        return redact(record)
    finally:
        ESCENARIO.reset(token)


def save(rows, folder):
    folder.mkdir(parents=True, exist_ok=True)
    (folder/'resultados.json').write_text(json.dumps(rows, ensure_ascii=False, indent=2)+'\n')
    fields = ['case_id','prompt_version','prompt_source','question','answer','expected','expected_tools',
              'quality','quality_reason','duration_s','tool_count','model_calls','errors','total_tokens',
              'cost_usd','cost_method','query_id','thread_id','langsmith_run_id','langfuse_trace_id']
    with (folder/'revision.csv').open('w', newline='') as f:
        w=csv.DictWriter(f, fieldnames=fields, extrasaction='ignore'); w.writeheader(); w.writerows(rows)


def main():
    load_dotenv(ROOT/'.env', override=False)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('accion', choices=['chat','registrar-prompts','comparar','incidentes','privacidad'])
    p.add_argument('--observabilidad', choices=['off','langsmith','langfuse','both'], default='off')
    p.add_argument('--fuente', choices=['local','remote'], default='local')
    p.add_argument('--version', choices=['v1','v2'], default='v2')
    p.add_argument('--hilo', default='s6-demo')
    p.add_argument('--mensaje')
    a=p.parse_args()
    if not a.hilo.strip(): p.error('El hilo no puede estar vacío')
    if a.accion=='registrar-prompts' and a.observabilidad!='both': p.error('Usa --observabilidad both')
    try:
        t=Telemetry.open(a.observabilidad)
    except ValueError as exc:
        p.error(str(exc))
    try:
        if a.accion=='registrar-prompts':
            register_prompts(t); print('Versiones registradas en prompts/remotos.json'); return
        model=crear_modelo()
        batch=uuid.uuid4().hex[:10]
        folder=ROOT/'resultados'/f'{a.accion}-{batch}'
        rows=[]
        if a.accion=='chat':
            while True:
                try: question=a.mensaje if a.mensaje is not None else input('Tú (/salir): ')
                except (EOFError, KeyboardInterrupt): break
                if question.strip()=='/salir': break
                if not question.strip():
                    if a.mensaje is not None: p.error('Mensaje vacío')
                    continue
                r=run_turn(model,t,question=question,thread=a.hilo,version=a.version,source=a.fuente)
                rows.append(r); save(rows,folder)
                print(r['answer']); print(f"{r['duration_s']} s | tools: {r['tool_count']} | errores: {r['errors']}")
                if a.mensaje is not None: break
        elif a.accion=='comparar':
            cases=json.loads((ROOT/'datos/test.json').read_text())
            if len(cases)!=10 or len({c['id'] for c in cases})!=10: raise ValueError('Se requieren 10 casos únicos')
            # Congelar datos y textos antes del primer resultado. Orden alternado por caso.
            (folder).mkdir(parents=True)
            (folder/'protocolo.json').write_text(json.dumps(dict(cases=cases,
                prompts={v:sha((ROOT/'prompts'/f'{v}.txt').read_text()) for v in ['v1','v2']},
                model=os.getenv('MODEL_ID','llama3.1'),temperature=0),ensure_ascii=False,indent=2))
            for i,c in enumerate(cases):
                for v in (['v1','v2'] if i%2==0 else ['v2','v1']):
                    thread=f'{batch}-{v}-{c["id"]}'
                    for setup in c.get('context',[]):
                        run_turn(model,t,question=setup,thread=thread,version=v,source=a.fuente,db=folder/'memoria.sqlite')
                    r=run_turn(model,t,question=c['question'],thread=thread,version=v,source=a.fuente,db=folder/'memoria.sqlite')
                    r.update(case_id=c['id'],expected=c['expected'],expected_tools=c['tools'])
                    rows.append(r); save(rows,folder)
                    print(c['id'],v,r['duration_s'],r['errors'],flush=True)
                    if any(e.startswith(('modelo:','clasificacion:')) for e in r['errors']):
                        raise RuntimeError('Fallo del modelo; resultados parciales guardados')
        else:
            scenarios=['fallo','retraso'] if a.accion=='incidentes' else ['normal']
            for scenario in scenarios:
                question='Consulta el ticket T-100' if a.accion=='incidentes' else 'Mi correo ficticio es alumno@example.com. ¿Qué correo he indicado?'
                r=run_turn(model,t,question=question,thread=f'{batch}-{scenario}',version=a.version,source=a.fuente,scenario=scenario,db=folder/'memoria.sqlite')
                rows.append(r); save(rows,folder)
                print(json.dumps(r,ensure_ascii=False,indent=2))
        print('Resultados:',folder)
    finally:
        t.close()

if __name__=='__main__': main()

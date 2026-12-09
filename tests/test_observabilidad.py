import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langgraph.checkpoint.memory import InMemorySaver
from grafo import crear_grafo
from herramientas import ESCENARIO, consultar_ticket
from observabilidad import Metricas
from privacy import redact, mask_spans
from gestor_prompts import resolve_prompt, sha, local_prompt
from telemetry import Telemetry

class Model(FakeMessagesListChatModel):
    def bind_tools(self, tools): return self

class Tests(unittest.TestCase):
    def test_trace_children_tokens_prompt(self):
        usage=dict(input_tokens=10,output_tokens=5,total_tokens=15)
        model=Model(responses=[AIMessage(content='{"modo":"CONSULTA"}',usage_metadata=usage),
              AIMessage(content='',tool_calls=[dict(name='consultar_ticket',args={'ticket_id':'T-100'},id='t')],usage_metadata=usage),
              AIMessage(content='T-100 en revisión',usage_metadata=usage),
              AIMessage(content='T-100 en revisión',usage_metadata=usage)])
        metrics=Metricas()
        g=crear_grafo(model,prompt='PROMPT APLICADO')
        r=g.invoke({'messages':[HumanMessage(content='Consulta T-100')]},{'callbacks':[metrics]})
        self.assertEqual(r['tool_count'],1)
        self.assertEqual(metrics.model_calls,4) # clasificador, petición, borrador, respuesta
        self.assertEqual(metrics.totals()['total_tokens'],60)
        self.assertTrue(any(x['kind']=='tool' and x['name']=='consultar_ticket' for x in metrics.steps))
        self.assertTrue(any(x['name']=='chatbot' for x in metrics.steps))

    def test_mask_messages_nested(self):
        data={'messages':[HumanMessage(content='alumno@example.com SECRET_DEMO_abc')],
              'api_key':'secret','input_tokens':12,'nested':{'output':'alumno@example.com'}}
        cleaned=redact(data)
        self.assertNotIn('alumno@example.com',json.dumps(cleaned))
        self.assertNotIn('SECRET_DEMO_abc',json.dumps(cleaned))
        self.assertEqual(cleaned['input_tokens'],12)
        self.assertIn('alumno@example.com',data['messages'][0].content)

    def test_mask_otel(self):
        p=SimpleNamespace(spans={'id':SimpleNamespace(attributes={'input':'alumno@example.com','output':'safe'})})
        out=mask_spans(params=p)
        self.assertNotIn('alumno@example.com',str(out))
        self.assertIn('[EMAIL_OCULTO]',str(out))

    def test_fault_and_delay(self):
        token=ESCENARIO.set('fallo')
        try:
            with self.assertRaises(TimeoutError): consultar_ticket.invoke({'ticket_id':'T-100'})
        finally: ESCENARIO.reset(token)
        token=ESCENARIO.set('retraso')
        try:
            with patch('herramientas.time.sleep') as sleep:
                self.assertTrue(consultar_ticket.invoke({'ticket_id':'T-100'})['ok']); sleep.assert_called_once_with(2)
        finally: ESCENARIO.reset(token)

    def test_missing_usage_is_null(self):
        m=Metricas(); m.model_calls=2; m.usages=[dict(input_tokens=1,output_tokens=1,total_tokens=2),None]
        self.assertIsNone(m.totals()['total_tokens'])

    def test_remote_hash_checked(self):
        from langchain_core.prompts import ChatPromptTemplate
        text=local_prompt('v1')
        ls=SimpleNamespace(pull_prompt=lambda *a,**k:ChatPromptTemplate.from_messages([('system',text)]))
        lf=SimpleNamespace(get_prompt=lambda *a,**k:SimpleNamespace(prompt=text))
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'manifest.json'
            path.write_text(json.dumps({'name':'test','versions':{'v1':{'sha256':sha(text),'langsmith_commit':'abc','langfuse_version':1}}}))
            with patch('gestor_prompts.MANIFEST',path):
                prompt,meta=resolve_prompt('v1','remote',SimpleNamespace(ls=ls,lf=lf))
                self.assertEqual(prompt.format_messages(messages=[])[0].content,text)
                lf.get_prompt=lambda *a,**k:SimpleNamespace(prompt='alterado')
                with self.assertRaises(ValueError): resolve_prompt('v1','remote',SimpleNamespace(ls=ls,lf=lf))

    def test_actual_system_prompt(self):
        from test_grafo import ModeloSimulado
        m=ModeloSimulado(AIMessage(content='hola')); m.decision='CONVERSACION'
        crear_grafo(m,prompt='PROMPT VERSION 2').invoke({'messages':[HumanMessage(content='hola')]})
        self.assertEqual(m.historiales[-1][0].content,'PROMPT VERSION 2')

if __name__=='__main__': unittest.main()

class SummaryTests(unittest.TestCase):
    def test_pending_not_counted_as_failure_and_partial_rejected(self):
        import csv
        from resumen import summarize
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'revision.csv'
            fields=['case_id','prompt_version','quality','quality_reason','duration_s','errors','total_tokens','cost_usd']
            with path.open('w') as f:
                w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
                for v in ['v1','v2']:
                    for i in range(10):
                        w.writerow(dict(case_id=str(i),prompt_version=v,quality='',quality_reason='',duration_s='1',errors='[]',total_tokens='',cost_usd=''))
            self.assertIn('| v1 | 0/10 | 0/0 |',summarize(path).read_text())
            path.write_text(','.join(fields)+'\n')
            with self.assertRaises(ValueError): summarize(path)

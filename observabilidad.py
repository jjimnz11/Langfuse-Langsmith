"""Métricas por llamada, sin sumar duraciones de padres e hijos."""
import time
from langchain_core.callbacks import BaseCallbackHandler


class Metricas(BaseCallbackHandler):
    def __init__(self):
        self.starts = {}
        self.steps = []
        self.usages = []
        self.model_calls = 0

    def start(self, run_id, kind, name):
        self.starts[str(run_id)] = (time.perf_counter(), kind, name)

    def end(self, run_id, error=None):
        item = self.starts.pop(str(run_id), None)
        if item:
            start, kind, name = item
            self.steps.append(dict(run_id=str(run_id), kind=kind, name=name,
                                   duration_s=round(time.perf_counter()-start, 4), error=error))

    def on_chain_start(self, serialized, inputs, *, run_id, **kwargs):
        self.start(run_id, 'node', kwargs.get('name') or (serialized or {}).get('name', 'chain'))

    def on_chain_end(self, outputs, *, run_id, **kwargs):
        self.end(run_id)

    def on_chain_error(self, error, *, run_id, **kwargs):
        self.end(run_id, type(error).__name__)

    def on_chat_model_start(self, serialized, messages, *, run_id, **kwargs):
        self.model_calls += 1
        self.start(run_id, 'model', (serialized or {}).get('name', 'modelo'))

    def on_llm_end(self, response, *, run_id, **kwargs):
        self.end(run_id)
        message = response.generations[0][0].message
        self.usages.append(message.usage_metadata)

    def on_llm_error(self, error, *, run_id, **kwargs):
        self.end(run_id, type(error).__name__)
        self.usages.append(None)

    def on_tool_start(self, serialized, input_str, *, run_id, **kwargs):
        self.start(run_id, 'tool', serialized.get('name', 'tool'))

    def on_tool_end(self, output, *, run_id, **kwargs):
        self.end(run_id)

    def on_tool_error(self, error, *, run_id, **kwargs):
        self.end(run_id, type(error).__name__)

    def totals(self):
        return {key: sum(u[key] for u in self.usages)
                if self.usages and len(self.usages) == self.model_calls and all(u and key in u for u in self.usages)
                else None for key in ('input_tokens', 'output_tokens', 'total_tokens')}

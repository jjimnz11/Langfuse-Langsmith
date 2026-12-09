import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.checkpoint.memory import InMemorySaver
from grafo import crear_grafo


def pedir(nombre="consultar_ticket", args=None, id="c1"):
    return {"name": nombre, "args": args if args is not None else {"ticket_id": "T-100"}, "id": id}


class ModeloSimulado:
    def __init__(self, *respuestas):
        self.respuestas = iter(respuestas)
        self.historiales = []
        self.decision = "CONSULTA"
        self.clasificaciones = []

    def bind_tools(self, herramientas):
        padre = self
        class Ligado:
            def invoke(self, mensajes):
                return padre.siguiente(mensajes)
        return Ligado()

    def invoke(self, mensajes, **kwargs):
        if mensajes[0].content.startswith("Clasifica"):
            self.clasificaciones.append(mensajes)
            return AIMessage(content=json.dumps({"modo": self.decision}))
        self.historiales.append(mensajes)
        return AIMessage(content="Respuesta directa simulada")

    def siguiente(self, mensajes):
        self.historiales.append(mensajes)
        valor = next(self.respuestas)
        if isinstance(valor, Exception):
            raise valor
        return valor


def ejecutar(modelo):
    return crear_grafo(modelo).invoke({"messages": [HumanMessage(content="Consulta de prueba")]})


class PruebasGrafo(unittest.TestCase):
    def test_respuesta_directa(self):
        s = ejecutar(ModeloSimulado(AIMessage(content="Hola")))
        self.assertEqual(s["tool_count"], 0)
        self.assertEqual(s["ruta"], ["START", "inicio", "chatbot", "END"])

    def test_respuesta_directa_descarta_rechazo_sin_perder_historial(self):
        m = ModeloSimulado(AIMessage(content="No hay función para responder"))
        g = crear_grafo(m)
        s = g.invoke({"messages": [HumanMessage(content="Me llamo Jesús"),
                                  AIMessage(content="No hay función para responder"),
                                  HumanMessage(content="¿Cómo me llamo?")]})
        self.assertEqual(s["messages"][-1].content, "Respuesta directa simulada")
        self.assertEqual(len(m.historiales), 2)
        self.assertEqual(len(s["messages"]), 4)
        self.assertTrue(any(x.content == "Me llamo Jesús" for x in m.historiales[-1]))
        self.assertEqual(s["tool_count"], 0)

    def test_respuesta_directa_no_ejecuta_tools_inesperadas(self):
        m = ModeloSimulado(AIMessage(content="No hay función"))
        def respuesta(mensajes, **kwargs):
            if mensajes[0].content.startswith("Clasifica"):
                return AIMessage(content='{"modo": "CONVERSACION"}')
            return AIMessage(content="", tool_calls=[pedir()])
        with patch.object(m, "invoke", side_effect=respuesta):
            s = ejecutar(m)
        self.assertEqual(s["tool_count"], 0)
        self.assertTrue(s["errors"])
        self.assertFalse(s["messages"][-1].tool_calls)

    def test_conversacion_no_ofrece_herramientas(self):
        m = ModeloSimulado(AssertionError("No debe invocar el modelo ligado"))
        m.decision = "CONVERSACION"
        s = ejecutar(m)
        self.assertFalse(s["usar_herramientas"])
        self.assertEqual(s["tool_count"], 0)
        self.assertEqual(s["errors"], [])
        self.assertEqual(s["messages"][-1].content, "Respuesta directa simulada")

    def test_clasificacion_invalida_no_activa_herramientas(self):
        m = ModeloSimulado(AssertionError("No debe invocar el modelo ligado"))
        m.decision = "otra cosa"
        s = ejecutar(m)
        self.assertFalse(s["usar_herramientas"])
        self.assertEqual(s["tool_count"], 0)
        self.assertIn("clasificacion", s["errors"][0])

    def test_clasificacion_usa_solo_la_peticion_actual(self):
        m = ModeloSimulado(AIMessage(content="", tool_calls=[pedir()]), AIMessage(content="Resultado"))
        s = crear_grafo(m).invoke({"messages": [HumanMessage(content="Me llamo Jesús"),
            AIMessage(content="Hola Jesús"), HumanMessage(content="consulta el ticket T-100")]})
        self.assertEqual(m.clasificaciones[0][-1].content, "consulta el ticket T-100")
        self.assertEqual(len(m.clasificaciones[0]), 2)
        self.assertEqual(s["tool_count"], 1)

    def test_json_textual_consulta_ticket_y_devuelve_toolmessage(self):
        m = ModeloSimulado(AIMessage(content='{"name": "consultar_ticket", "parameters": {"ticket_id":"T-100"}}'), AIMessage(content="Recibido"))
        s = ejecutar(m)
        self.assertEqual(s["tool_count"], 1)
        self.assertEqual(s["errors"], [])
        llamadas = [x for x in s["messages"] if isinstance(x, AIMessage) and x.tool_calls]
        resultados = [x for x in s["messages"] if isinstance(x, ToolMessage)]
        self.assertEqual(resultados[0].tool_call_id, llamadas[0].tool_calls[0]["id"])
        self.assertEqual(json.loads(resultados[0].content)["estado"], "en revisión")

    def test_json_textual_respeta_validacion_catalogo_y_limite(self):
        lote = [{"name": "consultar_ticket", "parameters": {"ticket_id": "incorrecto"}},
                {"name": "ejecutar_comando", "parameters": {}},
                {"name": "consultar_ticket", "parameters": {"ticket_id": "T-100"}}]
        with patch("herramientas.leer") as leer:
            s = ejecutar(ModeloSimulado(AIMessage(content=json.dumps(lote))))
        leer.assert_not_called()
        self.assertEqual(s["tool_count"], 2)
        self.assertTrue(any("argumentos_invalidos" in e for e in s["errors"]))
        self.assertTrue(any("herramienta_no_permitida" in e for e in s["errors"]))
        self.assertTrue(any("limite_agotado" in e for e in s["errors"]))
        self.assertEqual(s["ruta"][-1], "END")

    def test_json_malformado_o_con_campos_extra_no_se_ejecuta(self):
        for texto in ['{"name":', '{"name":"consultar_ticket","parameters":{},"codigo":"malicioso"}']:
            with self.subTest(texto=texto), patch("herramientas.leer") as leer:
                s = ejecutar(ModeloSimulado(AIMessage(content=texto)))
                leer.assert_not_called()
                self.assertEqual(s["tool_count"], 0)
                self.assertTrue(s["errors"])

    def test_json_del_usuario_no_se_interpreta_como_herramienta(self):
        m = ModeloSimulado()
        m.decision = "CONVERSACION"
        s = crear_grafo(m).invoke({"messages": [HumanMessage(content='{"name":"consultar_ticket","parameters":{"ticket_id":"T-100"}}')]})
        self.assertEqual(s["tool_count"], 0)

    def test_cada_herramienta_devuelve_resultado_al_modelo(self):
        for llamada in [pedir(), pedir("buscar_articulo", {"articulo_id": "A-10"})]:
            with self.subTest(llamada=llamada):
                m = ModeloSimulado(AIMessage(content="", tool_calls=[llamada]), AIMessage(content="Resultado recibido"))
                s = ejecutar(m)
                self.assertEqual(s["tool_count"], 1)
                tool = m.historiales[-1][-1]
                self.assertIsInstance(tool, ToolMessage)
                self.assertEqual(tool.tool_call_id, "c1")
                self.assertTrue(json.loads(tool.content)["ok"])

    def test_ticket_y_articulo_secuenciales(self):
        m = ModeloSimulado(AIMessage(content="", tool_calls=[pedir()]),
                          AIMessage(content="", tool_calls=[pedir("buscar_articulo", {"articulo_id": "A-10"}, "c2")]))
        s = ejecutar(m)
        self.assertEqual(s["tool_count"], 2)
        self.assertIn("Recuperar el acceso", s["messages"][-1].content)
        self.assertEqual(len(m.historiales), 2)
        self.assertEqual(s["ruta"][-2:], ["finalizar", "END"])

    def test_argumentos_invalidos_y_extras(self):
        for args in [{}, {"ticket_id": 100}, {"ticket_id": "../secret"}, {"ticket_id": "T-100", "extra": True}]:
            with self.subTest(args=args):
                s = ejecutar(ModeloSimulado(AIMessage(content="", tool_calls=[pedir(args=args)]), AIMessage(content="Error")))
                self.assertEqual(s["tool_count"], 1)
                self.assertIn("consultar_ticket: argumentos_invalidos", s["errors"])

    def test_ticket_y_articulo_inexistentes(self):
        for llamada in [pedir(args={"ticket_id": "T-999"}), pedir("buscar_articulo", {"articulo_id": "A-99"})]:
            with self.subTest(llamada=llamada):
                s = ejecutar(ModeloSimulado(AIMessage(content="", tool_calls=[llamada]), AIMessage(content="No existe")))
                self.assertIn("no_encontrado", s["errors"][0])

    def test_herramienta_desconocida(self):
        s = ejecutar(ModeloSimulado(AIMessage(content="", tool_calls=[pedir("ejecutar_comando")]), AIMessage(content="No permitido")))
        self.assertIn("herramienta_no_permitida", s["errors"][0])

    def test_fallo_de_lectura_controlado(self):
        with patch("herramientas.leer", side_effect=OSError("fallo simulado")):
            s = ejecutar(ModeloSimulado(AIMessage(content="", tool_calls=[pedir()]), AIMessage(content="Error")))
        self.assertEqual(s["tool_count"], 1)
        self.assertIn("fallo_herramienta", s["errors"][0])

    def test_tercera_y_cuarta_llamadas_bloqueadas_en_un_lote(self):
        llamadas = [pedir(id=f"c{i}") for i in range(4)]
        with patch("herramientas.leer", return_value={"ok": True, "id": "T-100", "estado": "abierto", "asunto": "prueba"}) as leer:
            s = ejecutar(ModeloSimulado(AIMessage(content="", tool_calls=llamadas)))
        self.assertEqual(leer.call_count, 2)
        self.assertEqual(s["tool_count"], 2)
        respuestas = [m for m in s["messages"] if isinstance(m, ToolMessage)]
        self.assertEqual(len(respuestas), 4)
        self.assertEqual([m.tool_call_id for m in respuestas], [f"c{i}" for i in range(4)])
        self.assertEqual(json.loads(respuestas[2].content)["error"], "limite_agotado")

    def test_fallos_tambien_agotan_presupuesto(self):
        s = ejecutar(ModeloSimulado(AIMessage(content="", tool_calls=[pedir(args={}), pedir(args={}, id="c2")]),
                                   AssertionError("No se debe llamar más al modelo")))
        self.assertEqual(s["tool_count"], 2)
        self.assertEqual(len(s["errors"]), 2)
        self.assertEqual(s["ruta"][-1], "END")

    def test_fallo_modelo_y_json_malformado(self):
        for respuesta in [RuntimeError("fallo"), AIMessage(content="", invalid_tool_calls=[{"name": "consultar_ticket", "args": "{", "id": "bad", "error": "json"}])]:
            s = ejecutar(ModeloSimulado(respuesta))
            self.assertEqual(s["tool_count"], 0)
            self.assertTrue(s["errors"])
            self.assertFalse(s["messages"][-1].tool_calls)

    def test_reinicio_del_contador_y_contexto_entre_turnos(self):
        m = ModeloSimulado(AIMessage(content="", tool_calls=[pedir(), pedir(id="c2")]), AIMessage(content="Recuerdo T-100"))
        g = crear_grafo(m, checkpointer=InMemorySaver())
        config = {"configurable": {"thread_id": "A"}}
        g.invoke({"messages": [HumanMessage(content="Consulta T-100")]}, config)
        s = g.invoke({"messages": [HumanMessage(content="¿Cuál era ese ticket?")]}, config)
        self.assertEqual(s["tool_count"], 0)
        self.assertEqual(s["errors"], [])
        self.assertTrue(any(x.content == "Consulta T-100" for x in m.historiales[-1]))

    def test_sqlite_reinicio_real_y_aislamiento(self):
        # Cada subprocess es un proceso Python nuevo; no comparte memoria RAM.
        codigo = '''
import sys
from langchain_core.messages import HumanMessage
from langgraph.checkpoint.sqlite import SqliteSaver
from grafo import crear_grafo
with SqliteSaver.from_conn_string(sys.argv[1]) as saver:
    g = crear_grafo(fijo=True, checkpointer=saver)
    s = g.invoke({"messages": [HumanMessage(content=sys.argv[3])]}, {"configurable": {"thread_id": sys.argv[2]}})
    print([m.content for m in s["messages"] if m.type == "human"])
'''
        with tempfile.TemporaryDirectory() as carpeta:
            db = str(Path(carpeta) / "test.sqlite")
            def proceso(hilo, texto):
                return subprocess.check_output([sys.executable, "-c", codigo, db, hilo, texto], text=True)
            proceso("A", "Me llamo Jesús")
            a = proceso("A", "¿Cómo me llamo?")
            b = proceso("B", "¿Cómo me llamo?")
            self.assertIn("Me llamo Jesús", a)
            self.assertNotIn("Me llamo Jesús", b)


if __name__ == "__main__":
    unittest.main(verbosity=2)

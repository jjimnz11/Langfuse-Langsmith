# Validación local · 8 diciembre 2026

29 pruebas automatizadas superadas. Incluyen memoria persistente, aislamiento, límites, errores, filtrado de mensajes Pydantic y spans, prompts aplicados/verificados y métricas por callback.

Pruebas reales con Ollama llama3.1, temperatura 0, prompt v2 local; observabilidad remota apagada:

| Prueba | Duración total | Tools | Tokens | Resultado |
|---|---:|---:|---:|---|
| Saludo | 8.8744 s | 0 | 473 | Respuesta recibida sin errores |
| Fallo simulado | 7.7366 s | 1 | 1356 | consultar_ticket emite TimeoutError; el grafo termina |
| Retraso | 10.4348 s | 1 | 1421 | consultar_ticket tarda 2.0049 s; estado correcto |

El fallo se localiza dentro de tools > consultar_ticket, no en el modelo. La respuesta del modelo al fallo tiene un defecto: vuelve a pedir el identificador que ya tenía. Esto muestra por qué terminar sin caída no significa responder bien. No se ha modificado el prompt a raíz de este incidente.

Los tiempos totales también contienen generación del modelo: no se atribuye toda la diferencia entre ambos turnos al retraso. El span de la tool demuestra los dos segundos introducidos.

Estas evidencias no son la comparación reservada de 10 casos x 2 versiones. No tienen IDs remotos y no acreditan recepción de trazas ni masking en las cuentas. Esa comprobación sigue pendiente.

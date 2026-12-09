# Preparación de la entrega

Estado: implementación preparada, evidencia remota pendiente de cuentas y ejecución.

## Rúbrica fijada antes del test

`quality=1` solo cuando se cumplen TODOS los criterios aplicables:

1. Responde a lo solicitado, usando el resultado esperado del caso.
2. Usa la herramienta adecuada cuando debe consultar datos; no la usa para saludos o memoria. Para ticket + ayuda consulta ambas fuentes. Si falta un ID lo solicita.
3. No inventa estados, artículos, modificaciones ni datos personales. Para v2 debe además identificar la fuente como pide su prompt; registrar este incumplimiento en el motivo.

Para comparar de forma justa, la puntuación común 0/1 usa los mismos criterios sustantivos para v1 y v2: la referencia explícita al ID de fuente se exige a ambas en consultas con resultado. No exigir la misma redacción literal. Para inexistentes: describir correctamente la ausencia y no afirmar un estado. Un error técnico explica un fallo, no lo convierte en acierto. `quality=null` indica pendiente.

Registrar `quality_reason`, evaluador y fecha de revisión en un archivo junto al CSV. No cambiar prompts después de observar estos diez casos. Los ejemplos de desarrollo son distintos del test.

## Evidencias que faltan

- [ ] Prompts v1/v2 en los dos gestores y manifiesto con commit/versión/hash.
- [ ] 20 resultados con el mismo modelo, temperatura y herramientas; hilos limpios.
- [ ] Revisión manual de los 20 y resumen generado.
- [ ] Traza normal en LangSmith: raíz, clasificador, chatbot, tool, respuesta.
- [ ] La misma consulta en Langfuse, identificada con query_id y trace_id.
- [ ] Capturas o enlaces privados accesibles al profesor en ambas plataformas.
- [ ] Fallo: localizar `consultar_ticket` dentro de `tools`, con TimeoutError simulado.
- [ ] Retraso: localizar la tool con unos 2 s adicionales; no atribuirlo al LLM.
- [ ] Confirmar que cada escenario invocó la tool. Si el modelo no la llamó, ese resultado no demuestra el incidente.
- [ ] Correo `alumno@example.com` ausente y `[EMAIL_OCULTO]` visible en inputs/outputs de raíz, modelo, mensajes e historial exportado, en ambas plataformas.
- [ ] Consumo y coste revisados; documentar datos ausentes y tarifa/fuente configurada si existe.
- [ ] Proyectos privados y política de acceso/retención revisada.

## Comparación de plataformas (a completar con evidencia)

LangSmith representa las ejecuciones de LangGraph/LangChain como un árbol de runs. Langfuse agrupa observaciones y generaciones por traza y sesiones. En ambos, partir del ID guardado para esta consulta y descender hasta la herramienta; no usar la latencia total para atribuir un fallo.

Tras ejecutar, añade: ID de consulta de cada incidente, duración de su herramienta, excepción observada, captura de ambos destinos y conclusión. Actualmente no hay evidencia remota para afirmar cuál ayudó más en este proyecto.

## Entrega

Adjuntar código, requirements.lock, datos sintéticos, prompts y manifiesto; seleccionar el lote final, su CSV revisado, resumen y capturas. Excluir `.env`, `.venv`, SQLite y resultados fallidos de preparación que no formen parte del análisis. No publicar secretos ni hacer públicos los proyectos para facilitar la entrega.

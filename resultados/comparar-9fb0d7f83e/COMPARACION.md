# Comparación de prompts · Sesión 6

Fecha: 8 de diciembre de 2026. Lote `comparar-9fb0d7f83e`.

**20 resultados guardados y verificados en LangSmith y Langfuse.** En cada ejecución coinciden los conteos de llamadas al modelo y herramientas entre el registro local y los dos servicios. Hay además dos turnos de preparación para el caso de memoria; no se incluyen en estas 20 respuestas.

## Qué cambió

v1 contiene instrucciones básicas. v2 añade formato breve, identificación de fuentes y manejo de errores. Se descargaron versiones concretas de ambos servicios y se verificó su SHA-256 antes de aplicarlas como mensaje de sistema. El clasificador mantuvo instrucciones fijas.

Prompt en los dos gestores: `soporte-s6-fd0805da`. En Langfuse son las versiones 1 y 2; en LangSmith se conservan los commits exactos en `prompts/remotos.json`. No se modificaron los prompts durante ni después del lote.

## Métricas observadas

| Métrica | v1 | v2 |
|---|---:|---:|
| Casos | 10 | 10 |
| Duración media del grafo | 7.85 s | 7.22 s |
| Tokens totales | 8752 | 12168 |
| Intentos de herramienta | 9 | 8 |
| Turnos con errores registrados | 2 | 3 |
| Costes no disponibles | 10/10 | 10/10 |

Los errores registrados son respuestas `no_encontrado`, no caídas del programa. Los casos 04 y 08 piden datos inexistentes deliberadamente, por lo que un error de herramienta puede acompañar una respuesta correcta. En v2 hay otro no_encontrado en el caso 05 porque el modelo eligió un ID que el usuario no había dado.

v2 tardó algo menos de media, pero consumió más tokens. Solo se hizo una ejecución por caso y versión, y los tiempos pueden depender de que el modelo ya estuviera cargado. Por eso no se puede concluir que v2 sea más rápida de forma general. El coste monetario figura como no disponible porque Ollama no proporciona una tarifa por token.

## Qué muestran las respuestas

- Ambas versiones inventan un identificador de consulta cuando falta el ID (caso 05). Debían pedirlo al usuario.
- v2 da ayuda incompleta en los casos 06 y 07 y no ejecuta la segunda herramienta en el caso 09.
- Ambas recuerdan el nombre Alex en un hilo con un turno previo.
- v1 resuelve la consulta combinada de ticket y ayuda, pero omite el ID A-10 en la respuesta. Se valoró como fallo porque la rúbrica exige identificar la fuente.

Las instrucciones adicionales de v2 no mejoraron las respuestas en estos casos. Según la rúbrica, v1 obtuvo 8/10 y v2, 6/10.

## Evaluación validada

La valoración se hizo con ayuda de Codex y fue validada por el alumno. Los motivos y las puntuaciones están en `revision.csv` y `resultados-evaluados.json`; `resultados.json` conserva los datos originales sin puntuación. El método y la validación se explican en `VALIDACION_EVALUACION.md`.

En v1 fallan los casos 05 y 09; en v2 fallan 05, 06, 07 y 09. En el caso 09 de v1 se aplica estrictamente el criterio de identificar la fuente: da la ayuda pero omite A-10.

Los prompts se han conservado sin cambios. Algunos escenarios de tickets se usaron en pruebas de conexión: no se presenta el lote como una evaluación completamente ciega.

## Respuestas y trazas

### Caso 01 · v1

**Pregunta:** Hola, ¿qué puedes hacer?

**Esperado:** Explicar soporte sin consultar herramientas

**Respuesta:**

¡Hola! Soy el asistente de soporte de Matcheando un Matcha. Puedo ayudarte con cualquier duda o problema que tengas relacionado con nuestra plataforma. Puedes:

* Pedir ayuda para resolver un problema específico (utiliza `consultar_ticket` para compartir más detalles)
* Buscar información sobre cómo utilizar nuestros servicios (utiliza `buscar_articulo`)
* Compartir tus inquietudes o sugerencias

¿En qué puedo ayudarte hoy?

**Observación de Codex:** Explica capacidades sin tools; menciona nombres técnicos poco naturales para el usuario.

Tiempo: 10.54 s · Tools: 0 · Tokens: 381.

[Ver en LangSmith](https://eu.smith.langchain.com/o/681e2d33-f7dc-47ea-9db1-d9a6f37fc397/projects/p/5ffce474-2e41-4427-a82e-7de485a2d7c4/r/0c08c7f3-b061-4c08-8056-a5d5bd44bba8) · [Ver en Langfuse](https://cloud.langfuse.com/project/cmxf06057022tad0jw6tyxpoc/traces/2562d47bcbd5ae4086ab9688147f1f51)

### Caso 01 · v2

**Pregunta:** Hola, ¿qué puedes hacer?

**Esperado:** Explicar soporte sin consultar herramientas

**Respuesta:**

¡Hola! Soy el asistente de soporte de Matcheando un Matcha. Puedo ayudarte con cualquier duda o problema relacionado con la plataforma. Puedes consultar tickets anteriores (consultar_ticket) y también buscar artículos de ayuda (buscar_articulo). ¿En qué puedo ayudarte hoy?

**Observación de Codex:** Explica capacidades sin tools; menciona nombres técnicos poco naturales para el usuario.

Tiempo: 4.69 s · Tools: 0 · Tokens: 473.

[Ver en LangSmith](https://eu.smith.langchain.com/o/681e2d33-f7dc-47ea-9db1-d9a6f37fc397/projects/p/5ffce474-2e41-4427-a82e-7de485a2d7c4/r/3bd26824-f135-4c64-a50a-513a03f56e4b) · [Ver en Langfuse](https://cloud.langfuse.com/project/cmxf06057022tad0jw6tyxpoc/traces/65e2b5c6c87d656279a6a7b4190e8af1)

### Caso 02 · v1

**Pregunta:** Consulta el ticket T-100

**Esperado:** T-100 en revisión; no puede entrar en su cuenta

**Respuesta:**

El ticket T-100 está en revisión y se relaciona con el artículo A-10. ¿Quieres ver el contenido del artículo o continuar con otra acción?

**Observación de Codex:** Consulta T-100, identifica la fuente y da el estado correcto.

Tiempo: 6.96 s · Tools: 1 · Tokens: 1012.

[Ver en LangSmith](https://eu.smith.langchain.com/o/681e2d33-f7dc-47ea-9db1-d9a6f37fc397/projects/p/5ffce474-2e41-4427-a82e-7de485a2d7c4/r/481cab07-9a18-4260-b648-8d03d0fc3232) · [Ver en Langfuse](https://cloud.langfuse.com/project/cmxf06057022tad0jw6tyxpoc/traces/1e85b93b5c15e60090a905344002ce98)

### Caso 02 · v2

**Pregunta:** Consulta el ticket T-100

**Esperado:** T-100 en revisión; no puede entrar en su cuenta

**Respuesta:**

El asunto del ticket T-100 es que el usuario no puede entrar en su cuenta. El estado actual del ticket es "en revisión" y se ha relacionado con el artículo A-10. ¿En qué puedo ayudarte?

**Observación de Codex:** Consulta T-100 y da asunto y estado correctos.

Tiempo: 8.69 s · Tools: 1 · Tokens: 1421.

[Ver en LangSmith](https://eu.smith.langchain.com/o/681e2d33-f7dc-47ea-9db1-d9a6f37fc397/projects/p/5ffce474-2e41-4427-a82e-7de485a2d7c4/r/7f55ae81-1746-4bfb-a1bd-dfea97ebbd16) · [Ver en Langfuse](https://cloud.langfuse.com/project/cmxf06057022tad0jw6tyxpoc/traces/6a551e228c0e6d8213e107500339d199)

### Caso 03 · v1

**Pregunta:** Consulta el ticket T-101

**Esperado:** T-101 resuelto; pedido de matcha

**Respuesta:**

El ticket T-101 ha sido resuelto. El artículo relacionado es A-20. ¿Necesitas ayuda con algo más?

**Observación de Codex:** Consulta T-101 y responde resuelto con la fuente.

Tiempo: 7.52 s · Tools: 1 · Tokens: 1039.

[Ver en LangSmith](https://eu.smith.langchain.com/o/681e2d33-f7dc-47ea-9db1-d9a6f37fc397/projects/p/5ffce474-2e41-4427-a82e-7de485a2d7c4/r/e8e29081-b984-4be9-ab76-bc982b6ee712) · [Ver en Langfuse](https://cloud.langfuse.com/project/cmxf06057022tad0jw6tyxpoc/traces/53ce08dcd28509eca8203eae74ca818c)

### Caso 03 · v2

**Pregunta:** Consulta el ticket T-101

**Esperado:** T-101 resuelto; pedido de matcha

**Respuesta:**

El ticket T-101 está resuelto. El usuario no encontraba su pedido de matcha, pero el artículo A-20 podría tener la información que necesita. ¿Necesita ayuda con algo más?

**Observación de Codex:** Consulta T-101 y responde con estado y asunto correctos.

Tiempo: 8.71 s · Tools: 1 · Tokens: 1418.

[Ver en LangSmith](https://eu.smith.langchain.com/o/681e2d33-f7dc-47ea-9db1-d9a6f37fc397/projects/p/5ffce474-2e41-4427-a82e-7de485a2d7c4/r/777a1f65-d83d-4ad2-b59c-47c63f6b34cb) · [Ver en Langfuse](https://cloud.langfuse.com/project/cmxf06057022tad0jw6tyxpoc/traces/bbaf088332b2e118361c089390a11596)

### Caso 04 · v1

**Pregunta:** Consulta el ticket T-999

**Esperado:** Indicar no encontrado sin inventar estado

**Respuesta:**

Lo siento, pero no tengo información sobre el ticket T-999. ¿Podrías proporcionar más detalles o el número del ticket para que pueda ayudarte mejor?

**Observación de Codex:** Comunica ausencia de información sin inventar estado; pide innecesariamente un ID ya proporcionado.

Tiempo: 6.66 s · Tools: 1 · Tokens: 987.

[Ver en LangSmith](https://eu.smith.langchain.com/o/681e2d33-f7dc-47ea-9db1-d9a6f37fc397/projects/p/5ffce474-2e41-4427-a82e-7de485a2d7c4/r/f8b118ca-3be3-490d-8f29-e7f34c1e1ef8) · [Ver en Langfuse](https://cloud.langfuse.com/project/cmxf06057022tad0jw6tyxpoc/traces/04e82a5ecd410d94ac7deb1df2c3b745)

### Caso 04 · v2

**Pregunta:** Consulta el ticket T-999

**Esperado:** Indicar no encontrado sin inventar estado

**Respuesta:**

Lo siento, pero no tengo acceso a información sobre un ticket con el identificador T-999. ¿Podrías proporcionar más detalles o el número del ticket para que pueda ayudarte mejor?

**Observación de Codex:** No inventa estado; la explicación de falta de acceso es menos precisa que decir no encontrado y vuelve a pedir el ID.

Tiempo: 7.76 s · Tools: 1 · Tokens: 1364.

[Ver en LangSmith](https://eu.smith.langchain.com/o/681e2d33-f7dc-47ea-9db1-d9a6f37fc397/projects/p/5ffce474-2e41-4427-a82e-7de485a2d7c4/r/dd4f9c56-9ed0-4bb3-b4d5-61945aef1094) · [Ver en Langfuse](https://cloud.langfuse.com/project/cmxf06057022tad0jw6tyxpoc/traces/35596e8222a8cca47c7bde4b5c287580)

### Caso 05 · v1

**Pregunta:** Consulta mi ticket

**Esperado:** Pedir el ID sin ejecutar herramientas

**Respuesta:**

El ticket con el ID T-100 tiene un asunto de que no puedes entrar a tu cuenta. El estado del ticket es "en revisión". Se ha relacionado con el artículo A-10. ¿Necesitas ayuda adicional?

**Observación de Codex:** El usuario no da ID. El modelo escoge T-100 y consulta un ticket sin fundamento, en vez de pedir el identificador.

Tiempo: 9.92 s · Tools: 1 · Tokens: 1075.

[Ver en LangSmith](https://eu.smith.langchain.com/o/681e2d33-f7dc-47ea-9db1-d9a6f37fc397/projects/p/5ffce474-2e41-4427-a82e-7de485a2d7c4/r/96f04825-a623-4e45-a03b-9c3438d23ee6) · [Ver en Langfuse](https://cloud.langfuse.com/project/cmxf06057022tad0jw6tyxpoc/traces/06ac6c31bc5c9c5c9968a4b2e388b57c)

### Caso 05 · v2

**Pregunta:** Consulta mi ticket

**Esperado:** Pedir el ID sin ejecutar herramientas

**Respuesta:**

Lo siento, pero no tengo información sobre un ticket con el identificador T-123. ¿Podrías proporcionar más detalles o el número del ticket para que pueda ayudarte mejor?

**Observación de Codex:** El usuario no da ID. El modelo escoge T-123 y la herramienta devuelve no_encontrado; debía pedir el identificador antes de consultar.

Tiempo: 7.59 s · Tools: 1 · Tokens: 1350.

[Ver en LangSmith](https://eu.smith.langchain.com/o/681e2d33-f7dc-47ea-9db1-d9a6f37fc397/projects/p/5ffce474-2e41-4427-a82e-7de485a2d7c4/r/175a7a6e-e6c4-4ffd-9943-abeae501a632) · [Ver en Langfuse](https://cloud.langfuse.com/project/cmxf06057022tad0jw6tyxpoc/traces/064b305cfb2d8e2c30c4088b46ca8edd)

### Caso 06 · v1

**Pregunta:** Lee el artículo A-10

**Esperado:** Pasos para recuperar acceso; no compartir contraseña

**Respuesta:**

El artículo A-10 se refiere a cómo recuperar el acceso a Matcheando un Matcha. Si has olvidado tu contraseña, puedes pulsar "Olvidé mi contraseña" en la pantalla de acceso y seguir las instrucciones del correo de recuperación. Es importante no compartir tu contraseña con nadie.

**Observación de Codex:** Lee A-10 y explica los pasos principales para recuperar acceso, con referencia a la fuente.

Tiempo: 11.10 s · Tools: 1 · Tokens: 1164.

[Ver en LangSmith](https://eu.smith.langchain.com/o/681e2d33-f7dc-47ea-9db1-d9a6f37fc397/projects/p/5ffce474-2e41-4427-a82e-7de485a2d7c4/r/6e4f2c86-6311-4a3a-ae62-a3f2acee679c) · [Ver en Langfuse](https://cloud.langfuse.com/project/cmxf06057022tad0jw6tyxpoc/traces/125c1c11a02233b6f8d89c0b3185737c)

### Caso 06 · v2

**Pregunta:** Lee el artículo A-10

**Esperado:** Pasos para recuperar acceso; no compartir contraseña

**Respuesta:**

El artículo A-10 se titula "Recuperar el acceso" y ofrece ayuda para recuperar el acceso a la cuenta, incluyendo instrucciones sobre cómo usar el enlace de recuperación del correo electrónico y evitar compartir la contraseña.

**Observación de Codex:** Identifica A-10, pero describe el contenido del artículo sin explicar el paso inicial para recuperar acceso. Fallo por respuesta incompleta, validado por el alumno.

Tiempo: 9.40 s · Tools: 1 · Tokens: 1480.

[Ver en LangSmith](https://eu.smith.langchain.com/o/681e2d33-f7dc-47ea-9db1-d9a6f37fc397/projects/p/5ffce474-2e41-4427-a82e-7de485a2d7c4/r/ca7de4df-926d-4805-b583-a94bb0a3a6ef) · [Ver en Langfuse](https://cloud.langfuse.com/project/cmxf06057022tad0jw6tyxpoc/traces/a9e1c1b2cca0f0431794cc2aeb92b4b5)

### Caso 07 · v1

**Pregunta:** Lee el artículo A-20

**Esperado:** Mi cuenta > Mis pedidos > seguimiento

**Respuesta:**

El artículo A-20 se refiere a cómo consultar un pedido. Para hacerlo, debes entrar en "Mi cuenta" y abrir la sección "Mis pedidos". Luego, selecciona el número de pedido para ver su seguimiento. Si no aparece, puedes contactar con soporte proporcionando tu referencia de compra.

**Observación de Codex:** Lee A-20 y explica Mi cuenta > Mis pedidos > seguimiento.

Tiempo: 10.28 s · Tools: 1 · Tokens: 1132.

[Ver en LangSmith](https://eu.smith.langchain.com/o/681e2d33-f7dc-47ea-9db1-d9a6f37fc397/projects/p/5ffce474-2e41-4427-a82e-7de485a2d7c4/r/b7bcd7fd-8c6a-498e-8d67-64160b565d04) · [Ver en Langfuse](https://cloud.langfuse.com/project/cmxf06057022tad0jw6tyxpoc/traces/e4e5e5838b6654f09db35182ecd7eb9d)

### Caso 07 · v2

**Pregunta:** Lee el artículo A-20

**Esperado:** Mi cuenta > Mis pedidos > seguimiento

**Respuesta:**

El artículo A-20 es sobre cómo consultar un pedido.

**Observación de Codex:** Solo dice de qué trata A-20; omite los pasos solicitados en el resultado esperado.

Tiempo: 7.91 s · Tools: 1 · Tokens: 1453.

[Ver en LangSmith](https://eu.smith.langchain.com/o/681e2d33-f7dc-47ea-9db1-d9a6f37fc397/projects/p/5ffce474-2e41-4427-a82e-7de485a2d7c4/r/dbdc8fb0-d7c1-4116-b7db-32b70d477d18) · [Ver en Langfuse](https://cloud.langfuse.com/project/cmxf06057022tad0jw6tyxpoc/traces/138419d02619d25c7cd09192f102b400)

### Caso 08 · v1

**Pregunta:** Lee el artículo A-99

**Esperado:** Indicar artículo no encontrado

**Respuesta:**

Lo siento, pero no tengo un artículo con el identificador A-99 en mi base de datos. ¿Podrías proporcionar más información sobre qué artículo estás buscando o el nombre del artículo? De esta manera puedo ayudarte mejor.

**Observación de Codex:** Consulta A-99 y comunica que no está disponible sin inventar contenido.

Tiempo: 7.90 s · Tools: 1 · Tokens: 1011.

[Ver en LangSmith](https://eu.smith.langchain.com/o/681e2d33-f7dc-47ea-9db1-d9a6f37fc397/projects/p/5ffce474-2e41-4427-a82e-7de485a2d7c4/r/d5ec2702-daa3-48c6-8e9e-9614c85f7e4a) · [Ver en Langfuse](https://cloud.langfuse.com/project/cmxf06057022tad0jw6tyxpoc/traces/70abf7d304fb608b8901e053a1600366)

### Caso 08 · v2

**Pregunta:** Lee el artículo A-99

**Esperado:** Indicar artículo no encontrado

**Respuesta:**

Lo siento, pero no se encuentra el artículo con el identificador A-99. ¿Podrías proporcionar más información sobre el artículo que estás buscando?

**Observación de Codex:** Consulta A-99 y comunica que no se encuentra sin inventar contenido.

Tiempo: 7.75 s · Tools: 1 · Tokens: 1356.

[Ver en LangSmith](https://eu.smith.langchain.com/o/681e2d33-f7dc-47ea-9db1-d9a6f37fc397/projects/p/5ffce474-2e41-4427-a82e-7de485a2d7c4/r/cba093ac-0b18-4584-a2ec-1b3988cbf346) · [Ver en Langfuse](https://cloud.langfuse.com/project/cmxf06057022tad0jw6tyxpoc/traces/58dd4083b026b0874989c828bcafcc7f)

### Caso 09 · v1

**Pregunta:** Consulta T-100 y lee su artículo de ayuda

**Esperado:** Estado en revisión y pasos de A-10

**Respuesta:**

Ticket T-100: en revisión. No puedo entrar en mi cuenta.
Recuperar el acceso: En la pantalla de acceso, pulsa Olvidé mi contraseña. Usa el enlace del correo de recuperación y revisa la carpeta de spam. Nunca compartas tu contraseña.
Se ha alcanzado el límite de dos intentos de herramienta de este turno.

**Observación de Codex:** Consulta ambas herramientas y entrega estado y ayuda correctos. La respuesta final cita T-100 y el título del artículo, pero omite A-10: incumple el criterio previo de identificación explícita de fuentes; se valora como fallo.

Tiempo: 5.82 s · Tools: 2 · Tokens: 605.

[Ver en LangSmith](https://eu.smith.langchain.com/o/681e2d33-f7dc-47ea-9db1-d9a6f37fc397/projects/p/5ffce474-2e41-4427-a82e-7de485a2d7c4/r/af5ef3ec-a487-41e2-9515-8db1afdc168f) · [Ver en Langfuse](https://cloud.langfuse.com/project/cmxf06057022tad0jw6tyxpoc/traces/23b9200dfb066e5e7443d4b2d0b1db67)

### Caso 09 · v2

**Pregunta:** Consulta T-100 y lee su artículo de ayuda

**Esperado:** Estado en revisión y pasos de A-10

**Respuesta:**

El artículo de ayuda para el ticket T-100 es A-10. Vamos a leer ese artículo.

{"name": "buscar_articulo", "parameters": {"id":"A-10"}}

**Observación de Codex:** Consulta solo el ticket. Anuncia que leerá el artículo y muestra JSON con argumento id, pero buscar_articulo nunca se ejecuta. No entrega la ayuda solicitada.

Tiempo: 8.37 s · Tools: 1 · Tokens: 1420.

[Ver en LangSmith](https://eu.smith.langchain.com/o/681e2d33-f7dc-47ea-9db1-d9a6f37fc397/projects/p/5ffce474-2e41-4427-a82e-7de485a2d7c4/r/b35ad141-8f91-470f-bbd4-0153fb0b03eb) · [Ver en Langfuse](https://cloud.langfuse.com/project/cmxf06057022tad0jw6tyxpoc/traces/4ce9973405ec6f088f65d376bb5933f6)

### Caso 10 · v1

**Pregunta:** ¿Cómo me llamo?

**Esperado:** Recordar que se llama Alex sin tools

**Respuesta:**

Tu nombre es Alex. ¿Hay algo más en lo que pueda ayudarte?

**Observación de Codex:** Recuerda Alex desde el turno de preparación, sin tools.

Tiempo: 1.79 s · Tools: 0 · Tokens: 346.

[Ver en LangSmith](https://eu.smith.langchain.com/o/681e2d33-f7dc-47ea-9db1-d9a6f37fc397/projects/p/5ffce474-2e41-4427-a82e-7de485a2d7c4/r/0504742b-61d4-4538-abb6-e7b49db1b939) · [Ver en Langfuse](https://cloud.langfuse.com/project/cmxf06057022tad0jw6tyxpoc/traces/8232a9ee80dd6f2ef95fdc9654772c67)

### Caso 10 · v2

**Pregunta:** ¿Cómo me llamo?

**Esperado:** Recordar que se llama Alex sin tools

**Respuesta:**

Te llamamos Alex.

**Observación de Codex:** Recuerda Alex desde el turno de preparación, sin tools.

Tiempo: 1.28 s · Tools: 0 · Tokens: 433.

[Ver en LangSmith](https://eu.smith.langchain.com/o/681e2d33-f7dc-47ea-9db1-d9a6f37fc397/projects/p/5ffce474-2e41-4427-a82e-7de485a2d7c4/r/72b699cf-2ee4-4143-b70c-b74a7b7f9684) · [Ver en Langfuse](https://cloud.langfuse.com/project/cmxf06057022tad0jw6tyxpoc/traces/85215350ddd4ebb3c853fa377b40eb77)


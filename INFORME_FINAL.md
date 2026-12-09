# Sesión 6 · Observabilidad del chatbot de soporte

Jesús Jiménez Pozo

Para esta práctica he partido del chatbot de soporte de la sesión 5 y he trabajado sobre una copia. El objetivo era ver cómo responde, cuánto tarda y qué ocurre cuando una herramienta falla. Para ello, el proyecto registra las mismas ejecuciones en LangSmith y Langfuse.

## Resultados de la comparación

Se probaron diez casos con cada versión del prompt y se comprobaron las 20 respuestas en ambas plataformas. La evaluación se realizó con ayuda de Codex y la validé como alumno: **v1 obtuvo 8/10 y v2, 6/10**.

| Métrica | v1 | v2 |
|---|---:|---:|
| Aciertos según rúbrica | 8/10 | 6/10 |
| Tiempo medio | 7.85 s | 7.22 s |
| Tokens totales | 8752 | 12168 |
| Intentos de herramienta | 9 | 8 |
| Turnos con no_encontrado | 2 | 3 |
| Coste monetario de proveedor | No disponible | No disponible |

v2 fue algo más rápida en esta prueba, pero consumió más tokens y obtuvo peores respuestas según la rúbrica. Añadir instrucciones al prompt no mejoró el resultado. Como solo se ejecutó una vez cada caso con cada versión, estos tiempos son orientativos: también influye que el modelo ya esté cargado al hacer una consulta.

## Cómo se hizo la prueba

El chatbot conserva la memoria en SQLite y dispone de herramientas de consulta de tickets y artículos. Puede hacer un máximo de dos intentos de herramienta por turno. LangSmith y Langfuse registran el recorrido completo, incluidas las llamadas de clasificación y redacción heredadas de la sesión 5.

Se utilizó llama3.1 con Ollama, temperatura 0, contexto de 8192 tokens y un máximo de generación de 512. Cada caso comenzó en una conversación nueva para cada versión, alternando el orden de v1 y v2. El caso 10, dedicado a la memoria, necesitó un mensaje previo por versión; esos dos mensajes de preparación no cuentan entre las 20 respuestas evaluadas.

El prompt se llama `soporte-s6-fd0805da` en las dos plataformas. Para cada prueba se descargó la versión correspondiente y se comprobó su contenido mediante SHA-256 antes de enviarlo al modelo. Las versiones y los commits utilizados están en `prompts/remotos.json`. El prompt del clasificador se mantuvo fijo.

Los ejemplos de desarrollo y los casos de evaluación están en archivos separados. Algunos escenarios de tickets ya se habían usado para comprobar la conexión, por lo que la evaluación no fue completamente ciega. Los prompts se conservaron sin cambios después de obtener los resultados.

## Criterios de evaluación y fallos encontrados

Cada respuesta recibe 1 punto si cumple lo solicitado y 0 si no lo cumple. La rúbrica exige usar la herramienta adecuada, evitar datos inventados e identificar las fuentes en las consultas con resultado. Que una ejecución termine sin excepciones no basta para considerarla correcta.

Estos fueron los problemas principales:

- **Caso 05:** ambas versiones eligieron un identificador de ticket que el usuario no había dado. Debían pedirlo antes de consultar.
- **Caso 06, v2:** la respuesta describe la ayuda disponible, pero omite el paso inicial para recuperar el acceso.
- **Caso 07, v2:** solo indica el tema del artículo, sin explicar los pasos de ayuda.
- **Caso 09, v1:** consulta el ticket y el artículo y da la ayuda, pero omite el identificador A-10. Según el criterio de fuentes de la rúbrica, se considera un fallo.
- **Caso 09, v2:** anuncia que va a consultar el artículo y muestra un JSON, pero no ejecuta `buscar_articulo` ni proporciona la ayuda.

Los casos 04 y 08 consultan datos que no existen a propósito. En ellos, responder que no se ha encontrado información es correcto, siempre que no se invente contenido.

Las respuestas originales, las puntuaciones y sus motivos están en `resultados/comparar-9fb0d7f83e/`. Como mejora futura, convendría comprobar que el identificador procede del mensaje o del historial antes de ejecutar la consulta. Esa mejora aún no se ha aplicado; los resultados corresponden al comportamiento observado durante la prueba.

## Pruebas de fallo y retraso

### Fallo de la herramienta

Se provocó un `TimeoutError` en `consultar_ticket`. El grafo capturó el fallo y pudo terminar el turno. Las trazas permiten localizarlo dentro de `tools > consultar_ticket`.

La ejecución duró **14.202 s**, de los que **0.0083 s** corresponden a la herramienta. El error registrado fue `consultar_ticket: fallo_herramienta`.

[LangSmith](https://eu.smith.langchain.com/o/681e2d33-f7dc-47ea-9db1-d9a6f37fc397/projects/p/5ffce474-2e41-4427-a82e-7de485a2d7c4/r/36334eb0-767d-4b47-9795-41707bfd21d0) · [Langfuse](https://cloud.langfuse.com/project/cmxf06057022tad0jw6tyxpoc/traces/fa6326325de7d1dc9cec6fd925594d62)

### Retraso de la herramienta

Se añadió una espera de dos segundos a `consultar_ticket`. La herramienta devolvió un resultado correcto, pero su duración aumentó hasta **2.0095 s**. El turno completo duró **15.764 s** y no registró errores.

[LangSmith](https://eu.smith.langchain.com/o/681e2d33-f7dc-47ea-9db1-d9a6f37fc397/projects/p/5ffce474-2e41-4427-a82e-7de485a2d7c4/r/5dbb6388-2ea1-4689-802a-82422daefee6) · [Langfuse](https://cloud.langfuse.com/project/cmxf06057022tad0jw6tyxpoc/traces/7ea6060dc01eb8660d0f72e86d5ad82d)

Los tiempos de un nodo y sus llamadas internas se solapan, por lo que no deben sumarse. Los archivos de `resultados/cierre-remoto/` incluyen los registros recuperados de los servidores para comprobar ambas pruebas.

## Privacidad y acceso

La prueba de privacidad utilizó un correo ficticio. Al revisar las entradas, salidas y metadatos de la traza principal y de sus pasos en ambas plataformas, el correo aparecía sustituido por `[EMAIL_OCULTO]`. La comprobación está en `resultados/cierre-remoto/privacidad-verificado.json`, junto con las exportaciones de LangSmith y Langfuse. De la copia de Langfuse también se retiró el identificador público de transporte que añade el servicio.

El filtrado se aplica mediante el cliente de LangSmith y las funciones `mask` y `mask_otel_spans` de Langfuse. Cubre los datos previstos en esta práctica, pero no detecta cualquier dato personal. Tampoco modifica el historial SQLite ni la entrada que recibe el modelo. Por eso se usan datos ficticios y se excluyen las bases locales de Git. Ollama procesa las consultas en el equipo.

Las trazas y los prompts se han mantenido privados; en LangSmith los prompts se registraron con `is_public=False`. Los enlaces requieren acceso a las cuentas, pero las capturas y exportaciones permiten revisar la entrega sin entrar en ellas. No se ha hecho una auditoría completa de los permisos de la organización.

La política propuesta es limitar el acceso al alumno y al profesor y conservar los datos durante 30 días o hasta la corrección. Después se eliminarían de las plataformas y de las copias locales. Esta política está documentada, pero no se ha programado el borrado automático ni configurado una regla de retención en las plataformas.

## Consumo y coste

El consumo suma los tokens de todas las llamadas al modelo de cada turno y está disponible para las 20 respuestas. Con Ollama no hay una tarifa de proveedor por token, así que `cost_usd` queda en `null`. Esto significa que el coste monetario no está disponible; no incluye la electricidad ni el equipo utilizado.

Esta es una limitación respecto al enunciado: los paneles no tienen un precio configurado para este modelo local. El proyecto permite introducir tarifas en `.env` si se dispone de una fuente que las justifique; en ese caso el importe se mostraría como una estimación.

## Qué aportaron las plataformas

LangSmith permitió seguir las llamadas del grafo y revisar qué recibió y devolvió cada paso. Langfuse mostró las observaciones y las llamadas al modelo con sus tiempos. En las pruebas de fallo y retraso, ambas ayudaron a localizar el problema en `consultar_ticket`.

El caso del ticket inventado muestra otro uso de las trazas: comparar lo que pidió el usuario con los argumentos que decidió enviar el modelo. La herramienta puede funcionar correctamente y, aun así, el chatbot estar consultando un identificador que nadie le ha proporcionado.

## Referencias

- https://langfuse.com/docs/observability/features/masking
- https://docs.langchain.com/langsmith/mask-inputs-outputs
- https://langfuse.com/guides/cookbook/prompt_management_langchain
- https://docs.langchain.com/langsmith/manage-prompts-programmatically
- https://docs.langchain.com/langsmith/smithdb-sdk-migration-runs
- https://langfuse.com/faq/all/deprecated-api-migration

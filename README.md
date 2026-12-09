# Sesión 6 · Observabilidad del soporte

Este proyecto amplía el chatbot de soporte de la sesión 5 con Langfuse y LangSmith. Permite seguir las llamadas al modelo y a las herramientas, medir sus tiempos y comparar dos versiones del prompt.

## Documentación y resultados

- [Informe final](INFORME_FINAL.md): método, resultados y conclusiones.
- [Informe en HTML](ABRIR_INFORME.html): versión para abrir en el navegador después de descargar el proyecto.
- [Comparación de las 20 respuestas](resultados/comparar-9fb0d7f83e/COMPARACION.md).
- [Puntuaciones y motivos de la evaluación](resultados/comparar-9fb0d7f83e/revision.csv).
- [Registros de fallo, retraso y privacidad](resultados/cierre-remoto/).
- [Capturas de LangSmith y Langfuse](evidencias/capturas/).

La comparación obtuvo **8/10 para v1 y 6/10 para v2**, con una evaluación asistida por Codex y validada por el alumno. Las 20 respuestas y las pruebas adicionales se comprobaron en ambas plataformas. Los tiempos y tokens están disponibles; el coste monetario de Ollama se explica como limitación en el informe.

## Empezar

Abre esta carpeta en VS Code y su terminal. Python 3.13, Ollama instalado y `llama3.1` descargado como en la sesión anterior.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.lock
python sesion6.py chat
```

Antes de ejecutar el chat, copia `.env.example` a `.env` y completa la configuración de las cuentas. Si ya existe un `.env` configurado, consérvalo. Este archivo queda excluido de Git, igual que los entornos y las bases SQLite. La plantilla `.env.example` sí se incluye en el repositorio.

El chat mantiene el contexto del hilo `s6-demo`. Usa `--hilo otro-nombre` para empezar otra conversación. `/salir` termina. La base está en `datos/sesion6.sqlite`, separada de la sesión anterior. Los antiguos archivos 01–05 se conservan para las pruebas de regresión; **la entrada de esta sesión es `sesion6.py`**.

## Crear las cuentas y conectar

1. Entra en [Langfuse Cloud UE](https://cloud.langfuse.com), crea tu cuenta y un proyecto llamado `sesion-6-soporte`. En la configuración del proyecto crea las API keys. Copia la pública a `LANGFUSE_PUBLIC_KEY` y la secreta a `LANGFUSE_SECRET_KEY` de `.env`. Mantén `LANGFUSE_BASE_URL=https://cloud.langfuse.com` si usas UE. [Documentación de las claves](https://langfuse.com/docs/api-and-data-platform/features/public-api).
2. Entra en [LangSmith](https://smith.langchain.com), crea tu cuenta y selecciona su región. En Settings > API Keys crea una clave y pégala en `LANGSMITH_API_KEY`. El proyecto de trazas se llama `sesion-6-soporte`. `.env` trae endpoint UE; si tu cuenta es US, usa `https://api.smith.langchain.com`. [Configuración oficial](https://reference.langchain.com/python/langsmith).
3. Mantén proyectos privados. No publiques trazas ni prompts; `registrar-prompts` crea prompts privados de LangSmith. Da acceso al profesor solo si corresponde; puedes entregar capturas filtradas.
4. Guarda las claves en `.env`. La aplicación carga ese archivo desde su propia carpeta.

## Recorrido de la práctica

La rúbrica utilizada está en `resultados/comparar-9fb0d7f83e/rubrica-referencia.md`. Usa `datos/desarrollo.json` para desarrollo; reserva `datos/test.json` hasta congelar los prompts.

```bash
# Registrar v1 y v2 en los DOS gestores y guardar IDs inmutables + hash.
python sesion6.py registrar-prompts --observabilidad both

# Recuperar texto exacto remoto y aplicarlo al modelo. Una sola ejecución, dos destinos.
python sesion6.py chat --observabilidad both --fuente remote --hilo s6-remoto

# También se puede elegir un único destino.
python sesion6.py chat --observabilidad langsmith --fuente remote --hilo s6-ls
python sesion6.py chat --observabilidad langfuse --fuente remote --hilo s6-lf

# 10 casos x 2 versiones. Orden alternado y un hilo limpio por versión/caso.
python sesion6.py comparar --observabilidad both --fuente remote

# Incidentes aparte del lote de evaluación.
python sesion6.py incidentes --observabilidad both --fuente remote

# Correo sintético: confirmar luego el filtrado en raíz Y descendientes.
python sesion6.py privacidad --observabilidad both --fuente remote
```

`prompts/remotos.json` guarda el commit de LangSmith, la versión de Langfuse y el hash SHA-256 de cada prompt. El modo remoto descarga ambos textos, comprueba que coinciden y usa ese contenido como mensaje de sistema. Cada resultado conserva estos datos para poder identificar el prompt utilizado. El clasificador mantiene sus instrucciones fijas.

Los archivos `prompts/v1.txt` y `v2.txt` contienen las versiones comparadas. v2 añade instrucciones sobre formato, fuentes y errores. Para repetir la comparación, hay que mantener esos textos; si se modifica un prompt, debe registrarse como una nueva versión y evaluarse en una prueba aparte. Los casos de desarrollo sirven para ajustar las instrucciones sin usar los del test.

## Resultados y métricas

Cada ejecución crea una carpeta distinta en `resultados/`, con JSON completo y CSV de revisión. En comparación se conserva además el protocolo: casos, hashes, modelo y temperatura. El caso de memoria añade un turno de preparación por versión; sus trazas no cuentan entre los 20 resultados evaluados. Los hilos y la base del lote están aislados.

- `duration_s`: tiempo del grafo, excluye descarga del prompt y vaciado de telemetría. No sumes duración de nodos y sus hijos.
- `steps`: duración de cada nodo, llamada al modelo y herramienta. Incluye la clasificación y la redacción adicional heredadas de S5.
- `tool_count`: intentos admitidos, incluidos fallos. `errors` incluye errores controlados aunque el turno termine.
- Tokens: se suman todas las llamadas al modelo del turno. Si alguna no informa consumo, el total es `null`.
- Coste: Ollama no proporciona un precio por token, por lo que el valor es `null`. La limitación y la posibilidad de usar tarifas justificadas se explican en el informe final.
- `quality`: pendiente (`null`/vacío) hasta revisión manual. La mera presencia de texto no acredita calidad.

La evaluación de esta entrega ya está completada. Para evaluar una nueva ejecución, rellena `quality` (0/1) y `quality_reason` en su `revision.csv`, conservando las respuestas y las métricas. Después genera el resumen:

```bash
python resumen.py resultados/comparar-ID/revision.csv
```

Genera un resumen con aciertos/revisados, cobertura, latencia, errores y datos ausentes. No presenta los no revisados como fallos ni como aciertos. Las pruebas sin cuentas usan `--observabilidad off --fuente local` y no sustituyen evidencias remotas.

## Privacidad y retención

LangSmith filtra las entradas, salidas y metadatos con `Client(hide_inputs=..., hide_outputs=..., hide_metadata=...)`. Langfuse utiliza `mask` y `mask_otel_spans`. El filtrado cubre correos, secretos de prueba y campos sensibles, tanto en las trazas como en los resultados exportados.

Las pruebas usan datos ficticios. El filtrado no modifica lo que recibe el modelo ni el historial SQLite, así que las bases locales quedan fuera de Git. El alcance de la comprobación, los permisos y la política de retención propuesta se detallan en [el informe final](INFORME_FINAL.md).

## Validación y procedencia

```bash
python -m unittest discover -s tests -v
```

Pruebas del grafo original y nuevas pruebas de callbacks, consumo, prompts aplicados, hashes remotos, filtrado y escenarios. Se conserva memoria tras reiniciar y aislamiento entre hilos.

Base: proyecto propio de S5. `telemetry.py`, `privacy.py` y el registro/resolución de prompts se adaptan del material del profesor `thepower-langchain/app/soporte`. Se mantiene el agente propio; no se adopta el modelo OpenRouter del ejemplo.

Referencias: [prompts Langfuse](https://langfuse.com/guides/cookbook/prompt_management_langchain), [prompts LangSmith](https://docs.langchain.com/langsmith/manage-prompts-programmatically), [masking Langfuse](https://langfuse.com/docs/observability/features/masking), [privacidad LangSmith](https://docs.langchain.com/langsmith/mask-inputs-outputs).

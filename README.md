# Sesión 6 · Observabilidad del soporte

## Carpeta principal del proyecto

**Trabaja y prepara GitHub desde esta carpeta: `soporte-observabilidad`.** Aquí están el código, tu configuración local, los resultados y las evidencias. El ZIP situado fuera de esta carpeta es solo una copia empaquetada para entrega; no es otro proyecto de trabajo.

- [Abrir el informe completo](ABRIR_INFORME.html).
- [Informe final en Markdown](INFORME_FINAL.md).
- [Comparación de las 20 respuestas](resultados/comparar-9fb0d7f83e/COMPARACION.md).
- [Evaluación validada](resultados/comparar-9fb0d7f83e/revision.csv).
- [Evidencias remotas de incidentes y privacidad](resultados/cierre-remoto/).
- [Capturas de las dos plataformas](evidencias/capturas/).

El `.env` con tus claves se mantiene solo en tu ordenador. `.gitignore` excluye configuración privada, entornos, bases de conversaciones y pruebas preliminares, y permite publicar los dos lotes finales de resultados y las evidencias. `.env.example` es la plantilla sin claves que sí se incluye.

## Estado de la entrega

**Cuentas conectadas, prompts v1/v2 registrados y comparación de 20 respuestas ejecutada y verificada en ambos servicios.** Consulta [el informe del lote](resultados/comparar-9fb0d7f83e/COMPARACION.md). Evaluación asistida validada por el alumno: v1 8/10 y v2 6/10. Incidentes remotos y privacidad verificados. Consulta INFORME_FINAL.md. El coste de Ollama sigue sin tarifa de proveedor disponible; esta limitación se documenta expresamente.

## Empezar

Abre esta carpeta en VS Code y su terminal. Python 3.13, Ollama instalado y `llama3.1` descargado como en la sesión anterior.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.lock
python sesion6.py chat
```

Tu `.env` local contiene la configuración de tus cuentas y queda excluido de Git. Si mueves el proyecto a otro equipo, copia `.env.example` a `.env`. Nunca subas `.env` a GitHub.

El chat mantiene el contexto del hilo `s6-demo`. Usa `--hilo otro-nombre` para empezar otra conversación. `/salir` termina. La base está en `datos/sesion6.sqlite`, separada de la sesión anterior. Los antiguos archivos 01–05 se conservan para las pruebas de regresión; **la entrada de esta sesión es `sesion6.py`**.

## Crear las cuentas y conectar

1. Entra en [Langfuse Cloud UE](https://cloud.langfuse.com), crea tu cuenta y un proyecto llamado `sesion-6-soporte`. En la configuración del proyecto crea las API keys. Copia la pública a `LANGFUSE_PUBLIC_KEY` y la secreta a `LANGFUSE_SECRET_KEY` de `.env`. Mantén `LANGFUSE_BASE_URL=https://cloud.langfuse.com` si usas UE. [Documentación de las claves](https://langfuse.com/docs/api-and-data-platform/features/public-api).
2. Entra en [LangSmith](https://smith.langchain.com), crea tu cuenta y selecciona su región. En Settings > API Keys crea una clave y pégala en `LANGSMITH_API_KEY`. El proyecto de trazas se llama `sesion-6-soporte`. `.env` trae endpoint UE; si tu cuenta es US, usa `https://api.smith.langchain.com`. [Configuración oficial](https://reference.langchain.com/python/langsmith).
3. Mantén proyectos privados. No publiques trazas ni prompts; `registrar-prompts` crea prompts privados de LangSmith. Da acceso al profesor solo si corresponde; puedes entregar capturas filtradas.
4. No pegues claves en el chat. La aplicación carga `.env` desde su propia carpeta.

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

`prompts/remotos.json` guarda el commit exacto de LangSmith, la versión numérica de Langfuse y SHA-256. En modo remoto ambos textos se descargan y se verifica su igualdad; el texto verificado se utiliza como mensaje de sistema en las llamadas de respuesta. El clasificador conserva sus instrucciones fijas. Cada resultado identifica versión, origen y hash. No se usa un alias mutable como `latest`.

Los archivos `prompts/v1.txt` y `v2.txt` son candidatos preparados; v2 añade formato, fuente y tratamiento de errores. No implica que v2 sea mejor hasta revisar la evaluación. Una vez registrados, no cambies el texto durante el experimento. Un cambio exige un nuevo registro/experimento, sin reutilizar el test para optimizar.

## Resultados y métricas

Cada ejecución crea una carpeta distinta en `resultados/`, con JSON completo y CSV de revisión. En comparación se conserva además el protocolo: casos, hashes, modelo y temperatura. El caso de memoria añade un turno de preparación por versión; sus trazas no cuentan entre los 20 resultados evaluados. Los hilos y la base del lote están aislados.

- `duration_s`: tiempo del grafo, excluye descarga del prompt y vaciado de telemetría. No sumes duración de nodos y sus hijos.
- `steps`: duración de cada nodo, llamada al modelo y herramienta. Incluye la clasificación y la redacción adicional heredadas de S5.
- `tool_count`: intentos admitidos, incluidos fallos. `errors` incluye errores controlados aunque el turno termine.
- Tokens: se agregan TODAS las llamadas al modelo del turno. Si alguna no informa consumo, el total es `null`.
- Coste: con Ollama no se recibe precio de proveedor; `null` significa no disponible, no cero. No incluye electricidad/hardware. Si dispones de una tarifa justificable, configura las dos tarifas en `.env`; el resultado será una **estimación** identificada como tal. Para ver coste en los paneles, configura allí el precio del modelo con una fuente justificable y captura esa configuración. Este punto queda pendiente; no se inventa una tarifa.
- `quality`: pendiente (`null`/vacío) hasta revisión manual. La mera presencia de texto no acredita calidad.

Rellena `quality` (0/1) y `quality_reason` en `revision.csv`, sin cambiar respuestas ni métricas. Después:

```bash
python resumen.py resultados/comparar-ID/revision.csv
```

Genera un resumen con aciertos/revisados, cobertura, latencia, errores y datos ausentes. No presenta los no revisados como fallos ni como aciertos. Las pruebas sin cuentas usan `--observabilidad off --fuente local` y no sustituyen evidencias remotas.

## Privacidad y retención

Se utiliza `Client(hide_inputs=..., hide_outputs=..., hide_metadata=...)` de LangSmith y `mask` + `mask_otel_spans` de Langfuse. Filtra correos, secretos de prueba y campos sensibles; no es un detector universal de datos personales. Solo usar datos sintéticos, incluidos los identificadores de hilo. Las claves se leen del entorno y nunca se incluyen en metadata.

El masking se aplica a telemetría y a los resultados exportados. **No transforma el historial SQLite ni la entrada al modelo.** Ollama corre localmente con la configuración de ejemplo. No publiques las bases SQLite. Retención propuesta para esta práctica: trazas y resultados sintéticos durante 30 días o hasta corregir la entrega; después eliminarlos del proyecto, copias locales y papelera según opciones de cada servicio. Es una política propuesta, no una regla ya configurada. Limita acceso al alumno y profesor.

## Validación y procedencia

```bash
python -m unittest discover -s tests -v
```

Pruebas del grafo original y nuevas pruebas de callbacks, consumo, prompts aplicados, hashes remotos, filtrado y escenarios. Se conserva memoria tras reiniciar y aislamiento entre hilos.

Base: proyecto propio de S5. `telemetry.py`, `privacy.py` y el registro/resolución de prompts se adaptan del material del profesor `thepower-langchain/app/soporte`. Se mantiene el agente propio; no se adopta el modelo OpenRouter del ejemplo.

Referencias: [prompts Langfuse](https://langfuse.com/guides/cookbook/prompt_management_langchain), [prompts LangSmith](https://docs.langchain.com/langsmith/manage-prompts-programmatically), [masking Langfuse](https://langfuse.com/docs/observability/features/masking), [privacidad LangSmith](https://docs.langchain.com/langsmith/mask-inputs-outputs).

# Sesión 6 · Observabilidad del chatbot de soporte

Entrega de Jesús Jiménez Pozo. Proyecto derivado de nuestro chatbot de la sesión 5. La sesión 5 no se ha modificado.

## Resultado

Prompts v1/v2 registrados en LangSmith y Langfuse; 20 respuestas comparadas y verificadas en ambas plataformas. Pruebas adicionales de fallo, retraso y filtrado ejecutadas y verificadas remotamente. Evaluación asistida por Codex validada por el alumno: **v1 8/10, v2 6/10**.

| Métrica | v1 | v2 |
|---|---:|---:|
| Aciertos según rúbrica | 8/10 | 6/10 |
| Tiempo medio | 7.85 s | 7.22 s |
| Tokens totales | 8752 | 12168 |
| Intentos de herramienta | 9 | 8 |
| Turnos con no_encontrado | 2 | 3 |
| Coste monetario de proveedor | No disponible | No disponible |

**Conclusión:** v2 fue algo más rápida en esta pasada, pero consumió más tokens y obtuvo peor valoración. Las instrucciones más detalladas no garantizaron mayor calidad. La muestra es pequeña, con una sola ejecución por caso/versión y efectos de calentamiento; no se afirma significación estadística.

## Diseño y reproducción

El grafo conserva memoria SQLite, herramientas de solo lectura y un máximo de dos intentos por turno. LangSmith recibe callbacks explícitos y Langfuse su callback de LangChain; ambos observan la misma ejecución. Los pasos de clasificación y redacción también se registran.

El lote utilizó llama3.1 en Ollama, temperatura 0, contexto 8192 y máximo de generación 512. Hubo diez hilos nuevos por versión, con orden alternado v1/v2. El caso 10 tiene un turno previo de preparación por versión; esos dos turnos están fuera de las 20 respuestas evaluadas.

Prompts: `soporte-s6-fd0805da`. Se descargaron versiones concretas de ambos gestores, se verificó SHA-256 y se aplicó el texto remoto al modelo. Los identificadores inmutables están en prompts/remotos.json. La clasificación tiene un prompt fijo que no cambia entre versiones.

Los ejemplos de desarrollo y los casos del lote están separados en archivos. Algunos escenarios de tickets se usaron previamente para comprobar la conexión; no se presenta la evaluación como completamente ciega. No se modificaron los prompts después de observar estos resultados.

## Rúbrica y valoración

Se exige responder lo solicitado, usar la herramienta adecuada cuando procede y no inventar datos; en consultas con resultado se exige identificación explícita de fuentes. Cada caso obtiene 1 si cumple y 0 si no. No se confunde terminar la ejecución con responder correctamente.

La valoración inicial fue asistida por Codex y validada expresamente por el alumno. La comparación completa, respuestas originales, motivos y validación se entregan en resultados/comparar-9fb0d7f83e.

- Caso 05: ambas versiones inventaron un identificador cuando faltaba. Debían pedirlo antes de llamar a la herramienta.
- Caso 06, v2: describe la ayuda pero omite el paso inicial de recuperación; se considera incompleta.
- Caso 07, v2: responde solo con el tema del artículo, sin los pasos esperados.
- Caso 09, v1: consulta ticket y artículo y da la ayuda, pero omite el ID A-10; falla bajo el criterio estricto de fuentes.
- Caso 09, v2: anuncia una consulta del artículo y muestra JSON, pero nunca ejecuta buscar_articulo; no entrega la ayuda solicitada.
- Casos 04 y 08: los no_encontrado son deliberados; se valoran como aciertos si se explica la ausencia sin inventar contenido.

La mejora futura propuesta es validar que el ID provenga del mensaje o del historial antes de ejecutar la consulta. No se aplica esa modificación al experimento ya congelado.

## Depuración con evidencia remota

### Fallo

La herramienta lanza TimeoutError de forma deliberada. El grafo captura el fallo y termina; el responsable es tools > consultar_ticket.

Duración total: 14.202 s. Duración de la herramienta: 0.0083 s. Errores registrados: ['consultar_ticket: fallo_herramienta'].

[LangSmith](https://eu.smith.langchain.com/o/681e2d33-f7dc-47ea-9db1-d9a6f37fc397/projects/p/5ffce474-2e41-4427-a82e-7de485a2d7c4/r/36334eb0-767d-4b47-9795-41707bfd21d0) · [Langfuse](https://cloud.langfuse.com/project/cmxf06057022tad0jw6tyxpoc/traces/fa6326325de7d1dc9cec6fd925594d62)

### Retraso

Se introduce una espera controlada de 2 segundos dentro de la herramienta. El resultado puede ser correcto aunque aumente la latencia. El responsable es tools > consultar_ticket.

Duración total: 15.764 s. Duración de la herramienta: 2.0095 s. Errores registrados: [].

[LangSmith](https://eu.smith.langchain.com/o/681e2d33-f7dc-47ea-9db1-d9a6f37fc397/projects/p/5ffce474-2e41-4427-a82e-7de485a2d7c4/r/5dbb6388-2ea1-4689-802a-82422daefee6) · [Langfuse](https://cloud.langfuse.com/project/cmxf06057022tad0jw6tyxpoc/traces/7ea6060dc01eb8660d0f72e86d5ad82d)

No se suman tiempos de padres e hijos: se superponen. Las exportaciones JSON contienen los pasos recuperados de los servidores, no solo el resumen local.

## Privacidad, acceso y retención

Se envió únicamente un correo ficticio en una prueba específica. Al recuperar de ambas plataformas los inputs, outputs y metadatos de la raíz y sus descendientes, el correo no aparece y se encuentra [EMAIL_OCULTO]. El detalle por observación está en privacidad-verificado.json. Los archivos privacidad-langsmith.json y privacidad-langfuse.json conservan las respuestas del servidor usadas en la comprobación; se omite además de la copia exportada el identificador público de transporte que añade Langfuse (no es la clave secreta).

LangSmith transforma inputs, outputs y metadata con su cliente; Langfuse aplica mask y mask_otel_spans antes de exportar. No es un detector universal de datos personales. No se incluyeron claves en los metadatos.

El masking de trazas no elimina datos del historial SQLite ni de la entrada al modelo. Por eso las bases se excluyen del paquete y se usan únicamente datos sintéticos. Ollama procesa las consultas localmente en esta configuración.

Acceso propuesto: solo alumno y profesor. No se han publicado trazas ni prompts durante esta práctica; el registro de prompts de LangSmith se hizo con is_public=False. Los enlaces privados requieren permiso de acceso; las capturas y exportaciones incluidas permiten corregir sin entrar en las cuentas. No se han auditado todos los permisos de organización ni se han cambiado miembros.

Retención propuesta: mantener trazas y resultados sintéticos durante 30 días o hasta la corrección; después eliminar de las plataformas y copias locales. Es una política documentada, no una eliminación programada ni una configuración remota aplicada.

## Consumo y coste

Los tokens se recogen de todas las llamadas al modelo de cada turno. En el lote están disponibles para las 20 respuestas. Ollama no devuelve una factura ni una tarifa de proveedor por token, de modo que cost_usd permanece null. No equivale a coste total cero: electricidad y hardware quedan fuera de esta medición.

**Limitación frente al enunciado:** no se ha configurado un precio monetario del modelo en los paneles porque no existe una tarifa de proveedor justificable para esta ejecución local. El proyecto admite tarifas explícitas en .env cuando se disponga de ellas; cualquier importe resultante se identifica como estimación. No se inventan precios para rellenar el campo.

## Cómo ayudan las plataformas

LangSmith permite seguir el árbol del grafo y contrastar inputs/outputs de cada llamada. Langfuse muestra observaciones y generaciones con sus duraciones. En el fallo, ambas sitúan TimeoutError en consultar_ticket; en el retraso, ambas permiten aislar la espera de la tool. En errores de calidad como el ID inventado, hay que comparar la petición del usuario con los argumentos enviados: un estado de ejecución correcto no detecta por sí solo esa equivocación.

## Referencias

- https://langfuse.com/docs/observability/features/masking
- https://docs.langchain.com/langsmith/mask-inputs-outputs
- https://langfuse.com/guides/cookbook/prompt_management_langchain
- https://docs.langchain.com/langsmith/manage-prompts-programmatically
- https://docs.langchain.com/langsmith/smithdb-sdk-migration-runs
- https://langfuse.com/faq/all/deprecated-api-migration


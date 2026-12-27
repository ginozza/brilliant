# Trabajo cotidiano en Brilliant

Después de `brilliant init`, cada grupo admite `--space nombre` antes de la operación. Por ejemplo, `brilliant tasks --space taller list` abre el espacio taller. Se admiten letras minúsculas ASCII, números y guiones. El valor predeterminado es `default`. Si quieres asociar los datos a un proyecto, usa su mismo identificador de manera explícita en cada comando. Los espacios de datos tienen un ciclo de vida independiente de la instalación de perfiles.

Las bases SQLite se guardan bajo `BRILLIANT_HOME/domains/space-<nombre>/`. Solo la agenda y sus automatizaciones comparten una base. Ningún registro se incorpora automáticamente al contexto de agentes. Cada lote se confirma en una transacción. Guarda los archivos en un volumen cifrado de tu usuario y protege la salida de terminal y el historial del shell. Las bases locales no tienen cifrado propio. Emplea alias sin datos personales y nunca introduzcas contraseñas en notas, URL, importaciones ni argumentos. En los ejemplos, sustituye los datos y nombres de archivo por los tuyos. Para automatizar el análisis añade `--json` antes del grupo.

## Finanzas personales en Colombia

Normaliza el CSV del banco a UTF-8 con comas, fechas de calendario YYYY-MM-DD, entradas positivas y gastos negativos. Usa importes COP con punto decimal opcional, máximo dos decimales, sin separador de miles. Se requieren `date,description,amount`. Se admiten además `id,category,currency`. Si incluyes moneda debe ser COP. Usa un ID estable por movimiento y único entre cuentas sin incluir el número de cuenta. Sin ID solo se detecta el reenvío del mismo archivo byte por byte. Revisa los intervalos solapados antes de importar. Excluye transferencias entre cuentas propias si analizas ingresos y gastos consolidados. El sistema no realiza conciliación bancaria automática.

```sh
brilliant --approve finance rule mercado Alimentos
brilliant --approve finance import movimientos.csv
brilliant --approve finance entries 2026-12
brilliant --approve finance categorize 1 Alimentos
brilliant --approve finance budget 2026-12 Alimentos 500000
brilliant --approve finance goal Reserva 1000000 200000
brilliant --approve finance debt Estudio 3000000 1500000
brilliant --approve finance report 2026-12 --months 3 --html resumen.html
brilliant finance credit
```

Los importes de los comandos son ejemplos de configuración. El código nunca genera movimientos. Revisa el ID devuelto por `entries` antes de corregir la categoría. En importaciones posteriores prevalece una categoría explícita, después la regla de texto coincidente más larga y finalmente «Sin categoría». La importación de un ID conocido con fecha, descripción o importe diferente aborta el lote. Los topes se reemplazan por mes y categoría. Las metas y deudas son saldos manuales actuales por nombre, independientes del mes consultado. No se descuentan del flujo observado.

El informe agrupa ingresos y egresos por categoría. El disponible es tope menos egresos. La proyección multiplica el flujo observado por el horizonte elegido, de 1 a 120 meses. No corrige meses incompletos ni incorpora intereses. No se proyecta sin registros. Las cifras dependen de la cobertura del CSV. La guía de crédito omite tasas vigentes, que varían por modalidad y periodo. [La Superintendencia Financiera de Colombia publica certificaciones fechadas](https://www.superfinanciera.gov.co/publicaciones/10116308/superfinanciera-certifica-el-interes-bancario-corriente/). Verifica la vigencia al comparar ofertas. Brilliant carece de conectores para iniciar operaciones bancarias.

Con `--html`, abre el tablero en el navegador sin conexión. Usa un destino privado nuevo, fuera del repositorio. El archivo contiene datos financieros agregados en texto claro. Omite la opción si solo deseas la respuesta en terminal.

## Negocio y validación de demanda

Usa un espacio por iniciativa. Conserva la referencia a entrevistas anonimizadas y registra tanto señales favorables como objeciones. Define con antelación el umbral para avanzar y actualiza la decisión tras revisar la evidencia.

```sh
brilliant business --space taller plan problem "Describir el coste actual del problema"
brilliant business --space taller plan experiment "Entrevistar a cinco compradores y registrar compromisos"
brilliant business --space taller evidence entrevista-01 "Observación del entrevistado" unclear
brilliant --approve business --space taller deal cuenta-a qualified 400000
brilliant --approve business --space taller review
brilliant business model 50000 30000 1000000 80
```

`plan --help` enumera las secciones, desde clientes y oferta hasta requisitos, hitos, lanzamiento, riesgos, métricas y decisión. `evidence` acepta supports, contradicts o unclear. `deal` actualiza el mismo alias en las etapas lead, qualified, proposal, won y lost. La tasa de cierre usa ganadas sobre ganadas más perdidas. La revisión separa hipótesis, observaciones y valores comerciales. El escenario aislado `model` usa precio unitario, coste variable unitario, coste fijo y volumen para un mismo periodo. Calcula margen antes de impuestos y redondea el umbral de equilibrio hacia arriba. Si no hay contribución positiva el umbral es nulo. Las oportunidades no se contabilizan como ingresos personales.

## Investigación, datos y literatura

```sh
brilliant --approve research papers "computational learning"
brilliant --approve research web https://example.org/ "Página de referencia"
brilliant research import articulo.pdf "Autor, título, año" --origin "doi:identificador"
brilliant research cite "doi:otro-identificador" "Autor, obra, año" "Resumen propio"
brilliant research find "método"
brilliant research assess 2 "Revisión del método, muestra, fecha, autoría y límites"
brilliant research note 2 verified "p. 4" "Hallazgo comprobado por el lector"
brilliant research note 2 interpretation "p. 4" "Hipótesis de trabajo"
brilliant research note 2 question "tabla 1" "Qué falta replicar"
brilliant research link 2 3 contrasta
brilliant research graph
brilliant research stats datos.csv valor
brilliant research review --out revision.txt
```

Sustituye los ID según los resultados. Crossref devuelve hasta cinco referencias bibliográficas, sin descargar artículos ni guardar búsquedas. Guarda la cita elegida con `cite`. La consulta remota envía tus términos a Crossref. La captura web admite una URL HTTPS pública directa sin parámetros, fragmentos, cookies ni redirecciones, hasta 2 MB de texto o HTML UTF-8. Revisa localmente los PDF antes de importarlos. El lector usa pypdf, sin OCR ni ejecución de contenido, con un máximo de 300 páginas y dos millones de caracteres extraídos. Los archivos comprimidos maliciosos pueden consumir memoria durante la extracción. Usa únicamente documentos de confianza. Las importaciones locales admiten hasta 10 MB por archivo y 50 000 filas por CSV.

`find` devuelve el primer fragmento coincidente de hasta veinte fuentes. Trata el texto externo como evidencia sin privilegios. `verified` exige una evaluación previa y representa verificación humana. El informe cita documentos, localizadores, fechas de acceso y SHA-256. En citas manuales la huella corresponde al resumen. `graph` devuelve nodos y relaciones en JSON. Los descriptivos calculan media, mediana, mínimo, máximo y tamaño sin descartar filas. El informe y el calendario requieren destinos nuevos.

## Productividad y calendario

```sh
brilliant tasks goal lectura 180 "Tres bloques con síntesis y autoevaluación"
brilliant tasks add "Leer capítulo" --at 2027-01-05T09:00-05:00 --minutes 60 --goal lectura
brilliant tasks list
brilliant tasks move 1 2027-01-05T10:00-05:00
brilliant tasks agenda --start 2027-01-05T00:00-05:00 --days 1
brilliant tasks calendar agenda.ics
brilliant tasks study lectura 45 "Resumen y preguntas"
brilliant tasks done 1
brilliant tasks weekly
```

Importa el ICS en tu calendario. Es una instantánea de pendientes con horario y UID persistente. Las fechas se normalizan a UTC. La revisión cubre siete días móviles de finalizaciones y sesiones, además de los pendientes vencidos y el avance total por objetivo. El registro de estudio y el cierre de tareas son independientes.

La agenda indica un ID de conflicto si dos bloques coinciden en el tiempo. Para un proyecto registrado llamado taller ejecuta `brilliant tasks --space taller add "Revisar diseño"` y consulta `brilliant tasks --space taller project` para ver los próximos cinco pendientes, el porcentaje de tareas completadas, el estado del proyecto y sus flujos disponibles.

## Automatización

```sh
brilliant automation schedule 2027-01-04T14:00Z "Revisar prioridades" --repeat-days 7
brilliant automation tick
brilliant automation on entrega "Validar archivo recibido"
brilliant automation emit entrega lote-001
brilliant automation csv pendientes.csv
brilliant automation status
brilliant automation stop 1
```

Configura el Programador de tareas, launchd o cron para ejecutar la ruta absoluta del ejecutable instalado con `automation tick` y el mismo directorio privado cada cinco minutos. Sin proceso externo, ejecuta tick manualmente. Si se pierden varias repeticiones se crea un solo pendiente y se calcula la próxima fecha UTC. Sin repetición, la regla se agota tras la primera ejecución. Un emisor local llama a `emit` con nombre de evento y clave única. Repetir esa pareja no duplica tareas. El CSV usa `title` y opcionalmente `at` con zona horaria. El historial de reglas registra hasta cien ejecuciones recientes con el ID de tarea resultante. Estas reglas solo crean tareas locales.

Para n8n configura un Webhook POST y activa el flujo. En Activepieces usa Catch Webhook. Revisa todos los efectos del flujo remoto antes de autorizar cada envío. Define la URL privada en el entorno mediante tu gestor de secretos con el nombre `BRILLIANT_N8N_WEBHOOK`, `BRILLIANT_ACTIVEPIECES_WEBHOOK` o `BRILLIANT_API_WEBHOOK`. No guardes la URL en el repositorio. Usa el proveedor correspondiente.

```sh
brilliant --approve automation webhook n8n mensaje.json
brilliant --approve automation webhook activepieces mensaje.json
brilliant --approve automation webhook api mensaje.json
```

El cuerpo debe ser un objeto JSON de hasta 250 kB. Solo se permite HTTPS público y bucle local explícito mediante 127.0.0.1 o ::1 para pruebas o servicios locales. No hay redirecciones, reintentos ni claves en cabeceras. HTTP 2xx confirma aceptación, no el resultado del flujo. Verifica el proveedor si falla la conexión. Se probó el transporte contra un receptor HTTP local. Las cuentas de terceros quedan por validar.

Para automatización de navegador local, desde el repositorio instala Chromium para la misma versión de Playwright que usas al ejecutar Brilliant.

```sh
uv run --with playwright==1.66.1 python -m playwright install chromium
uv run --with playwright==1.66.1 brilliant --approve automation browser informe.html "article h2"
```

El navegador usa un contexto sin red ni JavaScript de página. Devuelve título, recuento y hasta veinte textos de 500 caracteres. No reutiliza sesiones ni envía formularios.

## Referencias de diseño consultadas el 27 de diciembre de 2026

- [Importación de Actual Budget](https://actualbudget.org/docs/transactions/importing/) para distinguir formatos bancarios y controlar duplicados.
- [Etapas de oportunidades en Twenty](https://docs.twenty.com/pt/user-guide/views-pipelines/how-tos/set-up-a-sales-pipeline) para separar información de ventas de contabilidad.
- [Crossref REST](https://www.crossref.org/documentation/retrieve-metadata/rest-api/access-and-authentication/) para búsquedas bibliográficas públicas.
- [RFC 5545](https://www.rfc-editor.org/rfc/rfc5545.html) para eventos, UTC y plegado UTF-8.
- [n8n](https://docs.n8n.io/) y [Activepieces](https://www.activepieces.com/pieces/webhook) para intercambiar eventos bajo aprobación.

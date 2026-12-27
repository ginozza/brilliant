# Mapa de soluciones y límites de adopción

Consulta de fuentes primarias del 27 de diciembre de 2026. Las recomendaciones son de Brilliant.

Las capacidades indicadas provienen de documentación y repositorios de mantenedores. Las pruebas locales de Brilliant son evidencia independiente solo de los contratos probados. No se midieron proveedores entre sí ni se auditaron íntegramente repositorios externos.

## Negocio y operaciones

Para investigar demanda, comenzar con citas de entrevistas fechadas, alternativas actuales, precios observados y un umbral de conversión previo. Conservar las hipótesis en el PRD y vincular el experimento a una entrega. [Plane](https://github.com/makeplane/plane) permite gestionar esa planificación en infraestructura propia. [Linear](https://linear.app/developers/graphql) ofrece GraphQL cuando se prefiere delegar el alojamiento. La ventaja de [Twenty](https://github.com/twentyhq/twenty) es modelar relaciones y etapas comerciales fuera del gestor de tareas.

Para SaaS, distinguir adquisición por canal y página SEO, activación por cohorte, conversión, soporte y abandono. [PostHog](https://github.com/PostHog/posthog) cubre analítica de producto. [Metabase](https://github.com/metabase/metabase) consulta datos empresariales con acceso de lectura. Evitar enviar PII o texto libre de tickets. Para pedidos, inventario y contabilidad comparar módulos y coste de operación de [Odoo](https://github.com/odoo/odoo) y [ERPNext](https://github.com/frappe/erpnext). Validar localización contable por país antes de adoptar. Mantener un procedimiento con responsable, plazo y evidencia de cada cambio. Brilliant deja ERP, CRM y facturación fuera de la instalación predeterminada.

## Economía del hogar

[Actual Budget](https://github.com/actualbudget/actual) prioriza presupuesto local. [Firefly III](https://github.com/firefly-iii/firefly-iii) ofrece administración financiera autoalojada. [Maybe](https://github.com/maybe-finance/maybe) aparece archivado desde julio de 2025 y queda fuera de la selección. [Portfolio Performance](https://github.com/portfolio-performance/portfolio) resulta adecuado para estudiar rendimientos históricos. [LibreOffice](https://www.libreoffice.org/) permite revisar escenarios y fórmulas sin acceso bancario.

Recomendación para Colombia: separar ingresos, gastos, ahorro y cuota de deuda en COP de las cuentas empresariales. Conservar tasa, periodicidad, fecha, moneda y fuente de cada supuesto. Para comprobar publicaciones por periodo, consultar la [Superintendencia Financiera](https://www.superfinanciera.gov.co/) y el [Banco de la República](https://www.banrep.gov.co/). No fijar tasas en plantillas. Evitar extrapolar un rendimiento histórico a una promesa futura. Sin pagos ni custodia.

## Investigación

[OpenAlex](https://developers.openalex.org/) y [Semantic Scholar](https://api.semanticscholar.org/api-docs/) sirven para localizar obras, identificadores y relaciones de citación, con cuotas y autenticación propias. Conservar en [Zotero](https://www.zotero.org/support/) DOI, URL, versión y páginas. [Elicit](https://elicit.com/) y [NotebookLM](https://notebooklm.google/) pueden orientar lectura si se permite subir las fuentes. Comprobar cada afirmación frente al documento original y anotar discrepancias. Para datos y resultados reproducibles usar [Jupyter](https://jupyter.org/) aislado y [Quarto](https://quarto.org/) con entradas y entorno versionados. Un notebook recibido puede ejecutar código.

[Obsidian](https://help.obsidian.md/) y [Logseq](https://github.com/logseq/logseq) permiten relacionar notas. Conservar siempre el identificador de origen al construir un grafo. Las relaciones inferidas necesitan revisión. Mantener materiales de clientes en espacios independientes.

## Diseño

[Figma](https://developers.figma.com/docs/rest-api/) permite extraer datos de archivos con autorización. [Penpot](https://github.com/penpot/penpot) es una alternativa de diseño colaborativo con despliegue propio. Comenzar con tokens de marca, licencias de tipografía, rejilla, estados interactivos y contraste. Prototipar tamaños extremos. Exportar vectores con [Inkscape](https://inkscape.org/), limpiar fotografías con [GIMP](https://www.gimp.org/) y preparar vistas de producto con [Blender](https://www.blender.org/about/). Controlar procedencia y derechos antes de publicar.

## Productividad y eventos

[CalDAV](https://www.rfc-editor.org/rfc/rfc4791) facilita interoperabilidad y [Google Calendar](https://developers.google.com/calendar/api/guides/overview) ofrece API específica. Para bloques de trabajo conservar zona y UID para evitar duplicados. Para sesiones de aprendizaje reservar repaso y registrar evidencia de recuperación. Sincronizar eventos externos solo con alcance explícito y prueba de conflicto. [Node-RED](https://github.com/node-red/node-red) sirve para eventos locales, [n8n](https://github.com/n8n-io/n8n) y [Activepieces](https://github.com/activepieces/activepieces) para conectar SaaS. [Temporal](https://github.com/temporalio/temporal) ofrece ejecución durable a cambio de infraestructura. Se recomienda entrada idempotente, reintentos limitados y aprobación antes de efectos externos. Preferir API antes de automatizar un navegador con [Playwright](https://github.com/microsoft/playwright).

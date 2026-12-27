# Modelo de confianza

El almacén es privado de un solo usuario. El sistema operativo protege las bases e informes en reposo. Usa cifrado de disco. No utilices rutas de red, carpetas compartidas, ubicaciones públicas ni enlaces de directorio. Una cuenta con permiso de escritura en el almacén puede modificar el índice de hashes o el historial. Los registros no son inviolables.

Lecturas de documentación y creación de guías son locales. Registrar perfiles, crear proyectos y editar notas requiere una orden directa. La opción global --approve autoriza solo el comando solicitado. Se exige para inferencia, acceso a registros financieros y comerciales sensibles, envío por webhook, retirar datos, sincronizar clientes, instalar paquetes externos, ejecutar scripts audiovisuales y exportar o restaurar copias. Revisar cada destino, script y licencia. No hay código para iniciar transferencias, inversiones ni pagos. No conectes webhooks con capacidad de realizar operaciones financieras.

Los conectores leen credenciales de variables de entorno. Usa tu gestor local de secretos para inyectarlas únicamente en el proceso necesario. No ejecutes herramientas externas en un entorno con secretos cargados. Un script aprobado o un paquete nativo puede actuar con los permisos de tu cuenta. No hay sandbox para ellos. Usa archivos y modelos de origen fiable. Los clientes de terceros tienen sus propias políticas. Abrir un documento o modelo no fiable también puede afectar a un parser nativo.

El contexto puede incluir datos del brief, símbolos del repositorio, procedimientos y notas de proyecto. No introduzcas información privada que no deba quedar en un informe. La inferencia se conecta solo a direcciones de bucle local o carga pesos en el proceso. Revisa los registros y permisos del propio servidor. Los comandos y sus argumentos podrían quedar en el historial del terminal. Las trazas de Brilliant omiten argumentos y respuestas.

Ante incidencias desconecta el servicio, revoca credenciales en el proveedor si corresponde, conserva una copia protegida, revisa logs y verifica las huellas con skills validate. Restaura una copia anterior confiable en otra carpeta. Consulta SECURITY.md.

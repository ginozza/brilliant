# Respaldo cifrado

```sh
brilliant --approve backup create entorno.brl
brilliant --home recuperado --approve backup restore entorno.brl
brilliant --home recuperado doctor
```

Elige una ruta fuera del almacén. La consola pide una frase de al menos doce caracteres. Usa una frase aleatoria y única conservada por separado en un gestor. Para procesos no interactivos inyecta BRILLIANT_PASSPHRASE desde un almacén de secretos y retírala al finalizar. No hay recuperación de contraseña. AES-GCM autentica el contenido con una clave derivada mediante scrypt y sal aleatoria. Se rechazan archivos existentes en la creación y copias alteradas en la recuperación.

El archivo incluye todo el directorio privado, bases, datos retirados, trazas e informes hasta un total de 128 MiB originales. El proceso usa memoria proporcional al tamaño y debería realizarse sin otros escritores. No incluye variables de entorno, activos externos, configuraciones de clientes, modelos, programas ni cachés de render. La restauración valida el estado en una carpeta temporal. Si ya había una instalación válida, se conserva con sufijo .previous- e identificador aleatorio. Una carpeta ajena o datos corruptos no se reemplazan. En ese caso indica una nueva ruta.

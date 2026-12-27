# Activar Brilliant en Codex para Windows

Si ya ves **[x]** y **Trust Trusted** en el hook de Brilliant, déjalo marcado y pasa a la comprobación. La configuración de usuario se aplica a los proyectos que abras con ese perfil de Codex.

## Aprobar el hook

1. Si aún no instalaste Brilliant, completa la [instalación global](global.md#instalar-o-actualizar) y la [preparación del modelo semántico](semantic.md).
2. En PowerShell ejecuta `codex`. Dentro de Codex escribe `/hooks`. En la aplicación de escritorio también puedes abrir **Settings → Hooks**.
3. Abre **UserPromptSubmit**. La entrada puede llamarse **Unnamed hook**. Antes de confiar en ella, revisa estos campos.

   | Campo | Qué comprobar |
   | --- | --- |
   | Source | `User config` en `~\.codex\hooks.json` |
   | Command | El Python de `%LOCALAPPDATA%\Brilliant\bridge\Scripts\python.exe` seguido de `-I -m brilliant.hook codex` |
   | Mode | `Sync` |

   Windows puede abreviar carpetas como `BRILLI~1`. Si no reconoces el ejecutable o los argumentos, revisa la instalación antes de aprobarlo.
4. Selecciona la entrada de Brilliant y acepta la revisión de confianza si está pendiente. Comprueba que esté habilitada con **[x]** y que **Trust** indique **Trusted**. Los cambios se guardan automáticamente.
5. Abre una conversación nueva en la raíz del proyecto. Si cambia el comando tras una actualización, vuelve a revisarlo.

## Comprobar una ejecución real

Elige un proyecto con código y documentación. Prueba una petición normal sin mencionar Brilliant. Para un proyecto de compras puedes usar esta y adaptar el tema a tu código.

> Revisa el cálculo del total de compra. Sin herramientas ni cambios. Indica solo los archivos y los criterios de revisión ya disponibles en contexto.

En PowerShell, desde la raíz del repositorio de Brilliant, ejecuta lo siguiente. Sustituye `.` por la ruta entre comillas del proyecto probado si es otro.

```powershell
$py = "$env:LOCALAPPDATA\Brilliant\bridge\Scripts\python.exe"
& $py -I scripts\verify_clients.py .
```

- **Configuración**. Busca `'trust': 'trusted'`, `'enabled': True` y `errores 0`.
- **Ejecución**. Comprueba que la hora del último evento `codex` coincida con tu petición. El diagnóstico muestra el último evento real del cliente entre todos los proyectos. Para comprobar el aislamiento, repite la prueba en otra carpeta y compara las rutas de ambas respuestas.
- **Contenido**. Busca `state` igual a `injected`, `semantic` y `skill` en `True`, y valores positivos de `roles` y `references`. Los roles aportan criterios de especialistas. Su selección no inicia subagentes.

## Si algo falla

- **Falta la entrada**. Comprueba la [instalación global](global.md#instalar-o-actualizar) y vuelve a abrir Codex con el mismo perfil.
- **Aparece `untrusted` o está desmarcada**. Revisa la confianza y la activación por separado en `/hooks`.
- **Falta un evento reciente**. Inicia una sesión nueva y prueba con una tarea concreta. Una consulta por MCP o `recall` puede funcionar como respaldo sin ejecutar el hook.
- **Hay cero referencias**. Comprueba la raíz y el [índice del proyecto](../projects/vector-index.md). En una carpeta recién abierta, espera a que termine la indexación y repite la consulta con términos del proyecto.

## Ejemplo de verificación en dos proyectos

En sesiones nuevas de Codex, la petición de ejemplo produjo estas referencias sin llamar a herramientas durante la respuesta.

| Proyecto de prueba | Referencias recuperadas |
| --- | --- |
| Orbit | `precios_Orbit.md` y `calculo_Orbit.py` |
| Delta | `precios_Delta.md` y `calculo_Delta.py` |

En cada sesión se registraron dos referencias, dos roles y una skill. Codex recibió rutas y líneas para orientar la revisión. Para evaluar el cálculo hay que leer el contenido de esos archivos.

## Desactivar el hook

Para desactivar la inyección automática, desmarca solo esa entrada en `/hooks`. Las reglas globales y MCP siguen disponibles. Consulta también la [documentación oficial de hooks de Codex](https://developers.openai.com/codex/hooks/).

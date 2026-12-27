# Especialistas e inferencia

## Ruta local sin cuenta

El modelo de referencia es [Qwen2.5 0.5B Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF), cuantización Q4_K_M. Ejecuta `uv run brilliant models status` para revisar la copia local. En otra máquina, tras inicializar, usa `uv run brilliant --approve models fetch` para descargar 491400032 bytes y comprobar SHA-256. Se conserva bajo ~/.cache/brilliant, separado de las copias de datos. Para retirarlo elimina solo el archivo indicado por models status. Puedes sustituirlo por un archivo de confianza con BRILLIANT_GGUF.

Desde el repositorio ejecuta `.\ai.ps1 --approve workflows run review --project taller --brief "Revisar contrato" --infer` en PowerShell o `sh ai.sh --approve workflows run review --project taller --brief "Revisar contrato" --infer` en Unix. Los lanzadores usan uv, Python 3.12, el proyecto editable y llama-cpp-python 0.3.16 en un entorno independiente. El primer uso puede requerir compilador C++, CMake y varios minutos. En Windows se usaron herramientas de compilación Visual Studio. El modelo es pequeño y comete errores incluso de cálculo sencillo. Usa los comandos deterministas para cifras y revisa todas las respuestas. El lanzador establece BRILLIANT_MODEL=gguf solo durante esa llamada. Un agente registrado con modelo propio usa ese valor explícito.

## Otros modelos

Usa `brilliant agents list` y `brilliant agents inspect software-architect`. Para ampliar el catálogo ejecuta `brilliant agents register tutor examples/agent.json`. El agente hereda restricciones y procedimientos del perfil. Puedes indicar model en el JSON. Retíralo con `brilliant --approve agents remove tutor`.

Con Ollama iniciado y un modelo local instalado, sustituye NOMBRE por el identificador de `ollama list`.

```sh
brilliant --approve integrations test ollama
brilliant config set model NOMBRE
brilliant --approve agents ask software-architect --project taller --brief "Revisa el contrato de migración" --infer
brilliant --approve workflows run review --project taller --brief "Revisar esta propuesta de migración" --infer
```

Se usa [Ollama generate](https://docs.ollama.com/api/generate) en 127.0.0.1 puerto 11434. Revisa si el modelo elegido remite peticiones a la nube. Para un servidor local compatible con chat completions en 127.0.0.1 puerto 18081 usa `brilliant config set model llama:NOMBRE`. Para inferencia en proceso con llama-cpp-python y pesos GGUF locales usa `brilliant config set model gguf`, configura BRILLIANT_GGUF con la ruta del modelo y sigue la [guía de evaluación](../benchmarking/README.md). Los pesos y dependencias nativas son opcionales.

Sin --infer se produce una guía. Con inferencia las respuestas quedan en el informe local. El siguiente especialista recibe los últimos 1800 caracteres de la respuesta anterior. La lista de herramientas en un agente es descriptiva. No recibe terminal, archivos privados, permisos para publicar ni acceso al libro financiero. Los adaptadores de clientes son independientes de esta ruta de inferencia.

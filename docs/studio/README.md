# Creator Studio

Brilliant convierte un guion y archivos locales en MP4 H.264. Separa la carpeta de producción de tu repositorio público. Cada carpeta contiene el guion, los medios y las exportaciones. Copia la carpeta completa al migrar. Los archivos externos al directorio de datos de Brilliant requieren copia independiente.

## Primera pieza

Usa FFmpeg y FFprobe con libx264, drawtext, subtítulos libass y una fuente disponible. Comprueba la instalación con `ffmpeg -filters`. En Windows puedes instalar Gyan.FFmpeg con winget, en macOS ffmpeg con Homebrew, y en Ubuntu o WSL ffmpeg y fonts-dejavu-core con apt.

```sh
brilliant init
brilliant studio doctor
brilliant studio templates
brilliant studio new taller --template education --brief "¿Cómo separar voz e imagen? | Graba una palmada visible. | Alinea el pico de audio con el contacto."
brilliant studio render taller
brilliant studio prepare taller
```

Cada barra separa escenas. Los textos largos se dividen a 96 caracteres. El campo guide sugiere una estructura para cada uno de los diez formatos. Edita en studio.json el texto, la duración entera de 1 a 120 segundos, fps (24, 25, 30 o 60) y dimensiones pares. Revisa siempre la legibilidad, los márgenes y los derechos antes de publicar. El exportador comprueba duración, dimensiones, códec, presencia del audio solicitado y decodificación completa. También puedes repetir `brilliant studio check ruta.mp4`. Se genera un nombre distinto por exportación.

```sh
brilliant studio import taller plano.mp4 --scene 2
brilliant studio import taller foto.jpg --scene 3
brilliant studio import taller locucion.wav
brilliant studio import taller texto.srt
brilliant studio render taller
```

El encuadre llena la escena y recorta bordes. Los vídeos se repiten o truncan, sin audio original. El texto se superpone a la imagen. La única pista de audio empieza en cero, pasa por filtro de graves y normalización dinámica, y se rellena o corta al final. Para usar música propia o con licencia mezcla antes la pista con la narración. Las importaciones copian archivos sin sobrescribir y actualizan el manifiesto. Los SRT se incrustan en el vídeo.

Usa `brilliant --approve studio voice taller` para narrar el texto mediante System.Speech en Windows, say en macOS o espeak-ng en Linux. Ajusta la duración manualmente al ritmo de lectura. No se clonan voces. Para transcribir instala la CLI de [Whisper](https://github.com/openai/whisper) en un entorno compatible, por ejemplo con `uv tool install openai-whisper`. Ejecuta `brilliant --approve studio transcribe taller locucion.wav --model base` sobre el archivo importado. El primer uso descarga pesos. Revisa errores y solapamientos antes de renderizar.

## Composición animada

Con Node y npm, revisa primero la [licencia de Remotion](https://www.remotion.dev/docs/license) y comprueba tu elegibilidad. El flujo base con FFmpeg funciona sin Remotion. El comando setup ejecuta npm ci con bloqueo de versiones y scripts de instalación deshabilitados en una caché propia. Para reparar, repite setup. Para retirar estos módulos elimina únicamente la caché indicada por doctor. El primer render puede descargar Chromium. Para aprovechar un navegador instalado define BRILLIANT_CHROME con su ruta absoluta.

```sh
brilliant --approve studio setup
brilliant --approve studio render taller --engine remotion
```

Remotion anima títulos, geometría y progreso. Las escenas con archivos propios reemplazan las tarjetas animadas y conservan texto estático. Para una serie, guarda un guion por episodio y crea carpetas nuevas en un bucle de tu shell. El modo data ofrece una guía narrativa para las cifras, importa gráficas calculadas por separado.

## Material generado y herramientas externas

En ComfyUI revisa un flujo de [texto o imagen a vídeo](https://docs.comfy.org/tutorials/video/hunyuan/hunyuan-video), instala los pesos adecuados a tu GPU y sus licencias, y prueba el flujo. También se admiten grafos de vídeo a vídeo cuando el modelo y los nodos instalados lo permiten. Entradas y modelos deben existir en el servidor. Exporta en formato API, inspecciona los nodos, confirma que puedes compartir los datos y revisa costes.

```sh
brilliant --approve studio generate workflow_api.json --port 8188
brilliant --approve studio generate workflow_api.json --cloud
```

La primera variante solicita una tarea local a 127.0.0.1, la segunda usa COMFY_CLOUD_API_KEY en el entorno y puede generar cargos. [Comfy Cloud](https://docs.comfy.org/development/cloud/api-reference) recibe el grafo completo. El identificador confirma el envío. Revisa el resultado en ComfyUI, descarga el archivo y usa studio import. Se pueden incorporar vídeos generados fuera del sistema sin configurar ComfyUI.

Para MoviePy y Manim prepara Python 3.13 en un entorno independiente y apunta BRILLIANT_MEDIA_PYTHON a su ejecutable.

```sh
uv venv --python 3.13 .media
uv pip install --python .media moviepy==2.2.1 manim==0.19.0
```

Usa `$env:BRILLIANT_MEDIA_PYTHON=(Resolve-Path .media/Scripts/python.exe).Path` en PowerShell o `export BRILLIANT_MEDIA_PYTHON="$PWD/.media/bin/python"` en Bash. En Linux, Manim puede requerir Cairo, Pango y FFmpeg del sistema.

Ejecuta únicamente scripts revisados y proyectos de confianza. El directorio temporal y la reducción de variables de entorno **no aíslan la cuenta del usuario**. Los scripts Python se ejecutan con sus privilegios. Usa una máquina aislada para archivos de terceros.

```sh
brilliant --approve studio produce taller moviepy montaje.py --scene 1
brilliant --approve studio produce taller manim diagrama.py --scene 2
brilliant --approve studio produce taller blender escena.blend --scene 3
brilliant --approve studio produce taller motion-canvas fotogramas --scene 1
```

- MoviePy recibe un script autocontenido que debe escribir clip.mp4 con H.264 en el directorio de trabajo.
- Manim debe definir una subclase de Scene llamada BrilliantScene. Se renderiza en calidad media.
- Blender debe estar en PATH. Se desactiva la ejecución automática y se exporta la animación como PNG. Iguala los fps del proyecto.
- [Motion Canvas](https://motioncanvas.io/docs/rendering/) se conecta mediante su exportador de secuencias PNG. Elige una carpeta con fotogramas numerados consecutivamente. Brilliant codifica la secuencia a los fps de la producción. No controla el editor.

## Seguimiento y referencias

`brilliant studio stats metricas.csv` suma views, likes y shares y calcula interacciones por vista. Importa los conteos desde la plataforma y usa el mismo intervalo en las comparaciones. La publicación y la descarga de analíticas son manuales.

Fuentes técnicas consultadas el 27 de diciembre de 2026, además de los enlaces anteriores, [filtros FFmpeg](https://ffmpeg.org/ffmpeg-filters.html), [CLI Remotion](https://www.remotion.dev/docs/cli/render), [MoviePy](https://zulko.github.io/moviepy/) y [Manim](https://docs.manim.community/en/stable/tutorials/output_and_config.html).

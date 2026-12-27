# Evaluación reproducible

El 27 de diciembre de 2026 se ejecutaron 36 inferencias en Windows sobre CPU Intel i5-12450HX con Python 3.12, llama-cpp-python 0.3.16 compilado localmente, cuatro hilos, temperatura cero, semilla 42, contexto 4096 y límite de 32 tokens por respuesta. [Preguntas y comprobador](../../benchmarks/run.py). Las seis preguntas públicas y sintéticas cubren ingeniería, conversión comercial, presupuesto hipotético, fotogramas, lectura de fuentes y calendario. Se exige que la respuesta completa tras quitar espacios exteriores sea el número esperado.

Cada tarea se repite sin instrucciones, con una regla común de comprobación y con esa regla más objetivo y procedimiento del perfil. Es una comparación de mensajes en el mismo motor. No ejecuta cadenas completas de especialistas. Se hace una llamada por respuesta. El primer caso incluye la carga y las variantes posteriores pueden aprovechar caché. No se controló otra carga de la máquina. Cada fila agrega seis casos.

| Modelo y variante | Exactos | Tokens de entrada | Tokens de salida | Segundos |
|---|---:|---:|---:|---:|
| SmolLM2 base | 0/6 | 232 | 166 | 3,3958 |
| SmolLM2 regla | 0/6 | 274 | 190 | 1,9180 |
| SmolLM2 perfil | 0/6 | 767 | 160 | 2,7083 |
| Qwen base | 4/6 | 225 | 8 | 2,8821 |
| Qwen regla | 4/6 | 267 | 11 | 2,2893 |
| Qwen perfil | 4/6 | 650 | 9 | 4,9972 |

Los perfiles elevaron los tokens de entrada sin mejorar la coincidencia exacta. Qwen falló en fotogramas y programación en las tres variantes. SmolLM2 añadió explicaciones o falló el cálculo. Algunos textos alcanzaron el límite. No se infiere calidad profesional ni ahorro. Ningún acierto de la línea base se perdió en la variante de perfil de Qwen. Para SmolLM2 esa tasa no es calculable. No se midieron coste eléctrico, mantenibilidad, correcciones humanas ni retrabajo. La cobertura de pruebas de código se registra aparte.

[Respuestas SmolLM2](../../benchmarks/windows.json) · [Respuestas Qwen](../../benchmarks/qwen-windows.json). Fuentes de pesos [SmolLM2 135M Instruct Q4_K_M](https://huggingface.co/bartowski/SmolLM2-135M-Instruct-GGUF) y [Qwen2.5 0.5B Instruct Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF). SHA-256 respectivos `2e8040ceae7815abe0dcb3540b9995eaa1fa0d2ca9e797d0a635ae4433c68c2d` y `74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db`.

Desde la raíz ejecuta

```sh
uv run brilliant --approve models fetch
uv run --no-project --python 3.12 --with . --with llama-cpp-python==0.3.16 python benchmarks/run.py --model gguf --approve --out resultados.json
```

Busca los pesos de Qwen en la caché. Para otro archivo GGUF de confianza define BRILLIANT_GGUF. El fichero de salida debe ser nuevo. Para un modelo local de Ollama puedes usar `uv run python benchmarks/run.py --model NOMBRE --approve --out otra-prueba.json`. No se necesita ningún dato personal.

## Tamaño del contexto recuperado en 0.2.0

[Mediciones](../../benchmarks/context-windows.json) mediante [el script](../../benchmarks/context.py) y el tokenizador de Qwen instalado. La consulta de revisión produjo 136 tokens frente a 2623 del catálogo fuente completo. La búsqueda de símbolos produjo 32 tokens frente a 1002 del mapa JSON del paquete. Son tareas de selección con resultados parciales. Se excluyen instrucciones globales, definición de herramientas, entrada y salida del usuario, caché y llamadas adicionales. No se midió consumo total de los clientes ni se asume que cargaran antes el catálogo entero.

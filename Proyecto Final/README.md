# Asesor de componentes de PC (RAG)

Streamlit → FastAPI → Google AI (embeddings y Gemini) + ChromaDB.
Explica por gama (Baja, Media, Alta, Ultra) tarjetas de video, procesadores, RAM, fuentes, gabinetes y placas madre.

## Instalación (Python 3.13 probado)
    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env             # Windows: copy .env.example .env

Crea tu clave en https://aistudio.google.com/apikey y ponla en `.env`: `GOOGLE_API_KEY=...`. No subas `.env`.

## Ejecución (desde esta carpeta, dos terminales)
    uvicorn app.main:app --reload --port 8000
    streamlit run ui/streamlit_app.py

1. En la barra lateral pulsa **Indexar corpus de ejemplo**.
2. Pregunta: «¿Qué placa madre va bien con una RTX 5070?»

API documentada en http://localhost:8000/docs

    curl -X POST http://localhost:8000/ingest -F path=.
    curl -X POST http://localhost:8000/query -H "Content-Type: application/json" -d '{"question":"¿Qué memoria usa la RTX 5080?","top_k":4}'

## Bases de datos
| Base | Contenido usado | Licencia |
|---|---|---|
| [BuildCores OpenDB](https://github.com/buildcores/buildcores-open-db) | GPU, CPU, placas, RAM, fuentes, gabinetes | CC BY-NC-SA 4.0 (atribución, no comercial) |
| [pc-part-dataset](https://github.com/docyx/pc-part-dataset) | Listados de PCPartPicker (copia antigua) | MIT en el repositorio |
| [dbgpu](https://pypi.org/project/dbgpu/) | Verificación de memoria y consumo de GPU (datos de TechPowerUp) | Revisar sus términos antes de redistribuir |

ChromaDB es la base vectorial del sistema y no se cuenta entre las tres.
El resumen está en `data/08_fichas_bases_de_datos.md`. Para regenerarlo:

    git clone --depth 1 https://github.com/buildcores/buildcores-open-db bases/buildcores
    git clone --depth 1 https://github.com/docyx/pc-part-dataset bases/pcpart
    pip install dbgpu
    python scripts/build_data.py bases/buildcores bases/pcpart

## Abstención
1. Índice vacío.
2. Ningún chunk alcanza `MIN_SCORE` (0.55; score = 1 − distancia coseno).
3. Gemini responde `SIN_EVIDENCIA` porque el contexto no cubre la pregunta.

El valor 0.55 es inicial: ajústalo en `.env` según los scores que veas con tus preguntas.

## Preguntas de prueba
- ¿Qué memoria y consumo tiene la RTX 5070 y con qué placas hace sinergia?
- ¿Qué fuente de poder me conviene para una gama Ultra?
- Tengo una RTX 5060 y un Core i3, ¿qué procesador se recomienda?
- Fuera de dominio (debe abstenerse): ¿Quién ganó el mundial de fútbol de 1986?

## Aprendizaje
El agente aprende al indexar: sube documentos o escribe una nota en «Enseñar al agente». No reentrena el modelo.
Volver a ingerir un archivo con el mismo nombre reemplaza sus chunks.

## Ajustes opcionales en .env
`GEN_MODEL`, `EMBED_MODEL`, `MIN_SCORE`, `CHUNK_SIZE`, `CHUNK_OVERLAP`.
Si `GEN_MODEL` no está disponible para tu clave, cambia el nombre por uno que aparezca en AI Studio.

## Video de presentacion
"https://alumnosuady-my.sharepoint.com/:v:/r/personal/a24216432_alumnos_uady_mx/_layouts/15/stream.aspx?id=%2Fpersonal%2Fa24216432_alumnos_uady_mx%2FDocuments%2FInteligencia%20Artificial%2FShort%20screencast%20Proyecto%20Final.mp4&nav=eyJyZWZlcnJhbEluZm8iOnsicmVmZXJyYWxBcHAiOiJPbmVEcml2ZUZvckJ1c2luZXNzIiwicmVmZXJyYWxBcHBQbGF0Zm9ybSI6IldlYiIsInJlZmVycmFsTW9kZSI6InZpZXciLCJyZWZlcnJhbFZpZXciOiJNeUZpbGVzTGlua0NvcHkifX0&share=cQqFQ5GDrTIvQ47AI5ho1ZKAEgUD5ix_NaLeTabjl3YXwZs3ww"
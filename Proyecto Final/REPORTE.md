# Reporte: asesor de componentes de PC con RAG

## Dominio y corpus
Componentes de computadora de escritorio clasificados en cuatro gamas. Son 8 documentos Markdown (unas 3,400 palabras) que generan 22 chunks. Siete son guías por tema y uno resume tres bases de datos (BuildCores OpenDB, pc-part-dataset y dbgpu). La clasificación por gamas y las recomendaciones de sinergia son criterio del proyecto, no una norma de los fabricantes. Embeddings: `gemini-embedding-001`. Generación: `gemini-3.5-flash-lite`.

## Particionado
Ventanas de 220 palabras con 50 de solape. El tamaño permite conservar juntas una o dos secciones relacionadas (por ejemplo, las tarjetas de una gama y su fuente sugerida) sin mezclar demasiados temas, y el solape evita perder la relación entre ideas que quedan en el borde de dos chunks. Ambos valores son configurables.

## Abstención
Hay tres filtros: índice vacío; ningún chunk con score mayor o igual a 0.55 (1 − distancia coseno); y la instrucción a Gemini de contestar `SIN_EVIDENCIA` si el contexto no cubre la pregunta. En los tres casos la API responde con `abstained: true`, sin citas y con un mensaje explícito, sin error 500. El umbral es un valor inicial que debe calibrarse con preguntas reales.

## Qué hace cada pieza
- **Google AI, embeddings:** convierte chunks (`RETRIEVAL_DOCUMENT`) y preguntas (`RETRIEVAL_QUERY`) en vectores con el mismo modelo.
- **ChromaDB:** guarda en disco texto, metadatos (origen, título, posición) y vectores, y devuelve los k vecinos más cercanos por coseno. No genera embeddings.
- **Google AI, generación:** Gemini redacta en español usando solo los fragmentos numerados y cita `[n]`.
- **FastAPI:** coordina ingesta y consulta. **Streamlit:** solo hace peticiones HTTP a la API.

## Límites
Las especificaciones son de referencia y pueden variar por modelo. Los precios no se incluyen. Las generaciones de hardware que salgan después se agregan indexando documentos nuevos.

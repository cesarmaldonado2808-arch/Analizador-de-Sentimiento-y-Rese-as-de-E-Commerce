# E-Commerce Review Analyzer

Analizador de reseñas de e-commerce en Python que clasifica el sentimiento de cada comentario (`positive`, `negative`, `neutral`), extrae puntos fuertes y fallos específicos, y detecta casos que requieren atención operativa (devoluciones o productos defectuosos).

## Características

- **Salida estructurada con Pydantic:** validación estricta tanto por reseña (`ReviewAnalysis`) como en el reporte consolidado (`BatchAnalysisReport`).
- **Doble motor de análisis:**
  - `LLMReviewAnalyzer`: utiliza **Gemini** (`google-genai`) con esquema JSON estructurado.
  - `RuleBasedReviewAnalyzer`: respaldo local basado en reglas para pruebas rápidas sin consumir cuota de API.
- **Pruebas unitarias:** suite con `pytest` que valida la lógica de negocio y la integración con el SDK sin depender de red.

## Estructura del proyecto

```text
ecommerce-review-analyzer/
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md
├── src/
│   ├── __init__.py
│   ├── schemas.py
│   ├── analyzer.py
│   └── main.py
├── data/
│   └── sample_reviews.json
└── tests/
    └── test_analyzer.py
```

## Instalación y uso

1. **Clonar el repositorio y entrar al directorio:**
   ```bash
   https://github.com/cesarmaldonado2808-arch/Analizador-de-Sentimiento-y-Rese-as-de-E-Commerce.git
   ```

2. **Crear y activar el entorno virtual:**
   ```bash
   python -m venv .venv
   # Windows (PowerShell):
   .\.venv\Scripts\Activate.ps1
   # Linux/macOS:
   source .venv/bin/activate
   ```

3. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configurar variables de entorno (opcional para modo LLM):**
   ```bash
   cp .env.example .env
   # Edita .env y agrega tu GEMINI_API_KEY
   ```

5. **Ejecutar el analizador y las pruebas:**
   ```bash
   python -m src.main
   pytest
   ```

El reporte resultante se genera en `output/report.json`.

## Abrir la interfaz web (`index.html`)

La interfaz se encuentra en `app/static/index.html` y se sirve desde FastAPI en la ruta raíz (`GET /`).

1. Levanta el contenedor en PowerShell (desde `Analizador-de-Sentimiento-y-Rese-as-de-E-Commerce`):
   ```powershell
   docker build -t api-ia-proyecto .
   docker run -d --name mi-servidor-ia -p 8000:8000 --env-file .env api-ia-proyecto

El link de entrada
[http://127.0.0.1:8000/](http://127.0.0.1:8000/)

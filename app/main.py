from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from app.ai_service import analizar_resena_con_ia
from app.schemas import RespuestaResena, SolicitudResena

load_dotenv()

app = FastAPI(
    title="API Analizador de Reseñas de E-Commerce",
    description="Microservicio con FastAPI reutilizando el motor de análisis en src/",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = Path(__file__).resolve().parent
INDEX_HTML = BASE_DIR / "static" / "index.html"


@app.get("/")
def servir_interfaz():
    return FileResponse(INDEX_HTML)


@app.get("/health")
def estado_servidor():
    return {"status": "online", "framework": "FastAPI"}


@app.post("/analizar", response_model=RespuestaResena)
async def analizar_resena(solicitud: SolicitudResena):
    try:
        resultado = await analizar_resena_con_ia(
            texto=solicitud.texto,
            idioma=solicitud.idioma,
            review_id=solicitud.review_id,
            use_rules=solicitud.use_rules,
        )
        return RespuestaResena(exito=True, **resultado)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Error al procesar la reseña: {exc}",
        ) from exc
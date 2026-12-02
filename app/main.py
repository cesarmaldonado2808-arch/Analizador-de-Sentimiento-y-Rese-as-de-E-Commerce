from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from app.ai_service import analizar_resena_con_ia
from app.schemas import RespuestaResena, SolicitudResena

load_dotenv()

app = FastAPI(
    title="API Analizador de Reseñas de E-Commerce",
    description="Microservicio con FastAPI reutilizando el motor de análisis en src/",
    version="1.0.0",
)


@app.get("/health")
def estado_servidor():
    return {"status": "online", "framework": "FastAPI"}


@app.post("/analizar", response_model=RespuestaResena)
async def analizar_resena(solicitud: SolicitudResena):
    try:
        resultado = await analizar_resena_con_ia(
            texto=solicitud.texto,
            idioma=solicitud.idioma,
            use_rules=solicitud.use_rules,
            review_id=solicitud.review_id,
        )
        return RespuestaResena(
            exito=True,
            review_id=resultado["review_id"],
            sentimiento=resultado["sentimiento"],
            puntos_fuertes=resultado["puntos_fuertes"],
            fallos=resultado["fallos"],
            requiere_accion=resultado["requiere_accion"],
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Error interno al procesar con IA: {exc}",
        ) from exc
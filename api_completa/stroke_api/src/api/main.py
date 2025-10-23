# api/main.py

from fastapi.concurrency import asynccontextmanager, run_in_threadpool
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from utils.database import create_db_and_tables
from entities.image_model_loader import ImageModelLoader
from entities.model_loader import ModelLoader

from routers.detection_router import router as detection_router
from routers.health_router import router as health_router
from routers.predict_router import router as predict_router
from routers.features_router import router as features_router
from routers.auth_router import router as auth_router
from routers.dashboard_router import router as dashboard_router
from routers.history_router import router as history_router
from routers.patient_router import router as patient_router
from routers.report_router import router as report_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Controla o que acontece quando a aplicação inicia e quando encerra.
    """
    print("--- INICIANDO APLICAÇÃO ---")
    
    create_db_and_tables()
    
    print("--- Carregando todos os modelos e assets... ---")
    app.state.model_assets = await run_in_threadpool(ModelLoader)
    app.state.image_model_assets = await run_in_threadpool(ImageModelLoader)
    print("--- Carregamento de modelos concluído. ---")
    
    yield

    print("--- ENCERRANDO APLICAÇÃO... ---")
       
# --- Inicializa o FastAPI ---
app = FastAPI(
    title="Stroke Prediction API",
    description="API para prever o risco de AVC com base nos dados do paciente.",
    version="1.3.0",
    lifespan=lifespan
)
origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# --- Endpoints ---

@app.get("/")
async def root():
    return {"message": "Bem-vindo à API de Predição de AVC"}

app.include_router(detection_router)
app.include_router(health_router)
app.include_router(predict_router)
app.include_router(features_router)
app.include_router(auth_router, prefix="/auth")
app.include_router(dashboard_router)
app.include_router(history_router)
app.include_router(patient_router)
app.include_router(report_router)


# --- Bloco para execução local ---
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
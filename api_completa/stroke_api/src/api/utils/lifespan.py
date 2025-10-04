from fastapi import FastAPI
from fastapi.concurrency import asynccontextmanager, run_in_threadpool

from utils.image_model_loader import ImageModelLoader
from utils.model_loader import ModelLoader
from utils.database import create_db_and_tables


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
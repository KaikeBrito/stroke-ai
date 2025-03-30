from fastapi import FastAPI
from api.exceptions.custom_handlers import add_exception_handlers
from api.controllers.stroke_controller import StrokeController  
from api.utils.logger import configure_logging

def create_app():
    app = FastAPI(
        title="Stroke Prediction API",
        description="API para predição de risco de AVC em pacientes",
        version="1.0.0"
    )
    
    # Configurações
    configure_logging()
    add_exception_handlers(app)
    
    # Rotas
    app.include_router(StrokeController.router())
    
    return app

app = create_app()
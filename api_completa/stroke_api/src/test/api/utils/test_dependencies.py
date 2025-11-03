# api/dependencies.py

from fastapi import Request, HTTPException

def get_model_assets(request: Request):
    """
    Dependência para obter os assets do modelo de predição (tabular).
    Busca os assets carregados no estado da aplicação (app.state).
    """
    if not hasattr(request.app.state, 'model_assets'):
        raise HTTPException(status_code=503, detail="Assets do modelo de predição não foram carregados.")
    return request.app.state.model_assets

def get_image_model_assets(request: Request):
    """
    Dependência para obter os assets do modelo de imagem.
    Busca os assets carregados no estado da aplicação (app.state).
    """
    if not hasattr(request.app.state, 'image_model_assets'):
        raise HTTPException(status_code=503, detail="Assets do modelo de imagem não foram carregados.")
    return request.app.state.image_model_assets
from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse

async def generic_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"message": "Internal server error", "detail": str(exc)}
    )

def add_exception_handlers(app):
    app.add_exception_handler(Exception, generic_exception_handler)
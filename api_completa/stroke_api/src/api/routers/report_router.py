# api/routers/report_router.py

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import io

from utils.database import get_db
from services.security_service import get_current_user
from services.report_service import generate_patient_report_pdf
from entities.user import User

router = APIRouter()

@router.get("/patient/{patient_id}", tags=["Reports"])
def get_patient_report(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user) # Rota protegida
):
    """
    Gera e retorna um relatório em PDF para um paciente específico.
    """
    try:
        pdf_bytes = generate_patient_report_pdf(db, patient_id)
        
        filename = f"Relatorio_Paciente_{patient_id}.pdf"
        headers = {
            'Content-Disposition': f'attachment; filename="{filename}"'
        }
        
        return StreamingResponse(io.BytesIO(pdf_bytes), media_type="application/pdf", headers=headers)

    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao gerar o relatório: {e}")
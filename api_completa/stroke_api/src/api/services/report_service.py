# services/report_service.py

import io
from sqlalchemy.orm import Session, joinedload
from fastapi import HTTPException
from jinja2 import Environment, FileSystemLoader
from xhtml2pdf import pisa
from datetime import datetime

from entities.patient import Patient
from configuration.app_config import SRC_DIR

def generate_patient_report_pdf(db: Session, patient_id: int) -> bytes:
    """
    Busca os dados de um paciente e seu histórico, e gera um relatório em PDF.
    """
    # 1. Busca o paciente e pré-carrega seus históricos com 'joinedload' para eficiência
    patient = db.query(Patient).options(
        joinedload(Patient.clinical_predictions),
        joinedload(Patient.image_analyses)
    ).filter(Patient.id == patient_id).first()

    if not patient:
        raise HTTPException(status_code=404, detail="Paciente não encontrado")

    # 2. Configura o Jinja2 para encontrar o template HTML
    template_dir = SRC_DIR / "templates"
    env = Environment(loader=FileSystemLoader(template_dir))
    template = env.get_template("report_template.html")

    # 3. Prepara o contexto de dados para o template
    context = {
        "patient": patient,
        "clinical_predictions": sorted(patient.clinical_predictions, key=lambda p: p.created_at, reverse=True),
        "image_analyses": sorted(patient.image_analyses, key=lambda i: i.created_at, reverse=True),
        "current_date": datetime.now().strftime('%d/%m/%Y')
    }

    # 4. Renderiza o HTML com os dados do paciente
    rendered_html = template.render(context)

    result_file = io.BytesIO()

    pisa_status = pisa.CreatePDF(
        io.StringIO(rendered_html), 
        dest=result_file             
    )

    if pisa_status.err:
        raise RuntimeError("Erro ao gerar o PDF com xhtml2pdf.")

    result_file.seek(0)
    return result_file.read()
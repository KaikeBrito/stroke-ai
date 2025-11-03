# services/dashboard_service.py

from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from datetime import datetime, timezone
from dateutil.relativedelta import relativedelta

from entities.clinical_prediction import ClinicalPrediction
from entities.image_analysis import ImageAnalysis
from schemas.schemas import StatCard, DashboardStats

def _calculate_change_percent(current_count: int, previous_count: int) -> float:
    """Calcula a variação percentual, tratando a divisão por zero."""
    if previous_count == 0:
        return 100.0 if current_count > 0 else 0.0
    
    change = ((current_count - previous_count) / previous_count) * 100
    return round(change, 2)

def get_dashboard_statistics(db: Session) -> DashboardStats:
    """
    Consulta o banco de dados e calcula todas as estatísticas para o dashboard.
    """
    now = datetime.now(timezone.utc)
    start_of_current_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    start_of_previous_month = start_of_current_month - relativedelta(months=1)

    # --- 1. Avaliações Realizadas (Clínicas) ---
    current_assessments = db.query(func.count(ClinicalPrediction.id)).filter(ClinicalPrediction.created_at >= start_of_current_month).scalar()
    previous_assessments = db.query(func.count(ClinicalPrediction.id)).filter(
        ClinicalPrediction.created_at >= start_of_previous_month,
        ClinicalPrediction.created_at < start_of_current_month
    ).scalar()
    total_assessments = db.query(func.count(ClinicalPrediction.id)).scalar()

    # --- 2. Imagens Analisadas ---
    current_images = db.query(func.count(ImageAnalysis.id)).filter(ImageAnalysis.created_at >= start_of_current_month).scalar()
    previous_images = db.query(func.count(ImageAnalysis.id)).filter(
        ImageAnalysis.created_at >= start_of_previous_month,
        ImageAnalysis.created_at < start_of_current_month
    ).scalar()
    total_images = db.query(func.count(ImageAnalysis.id)).scalar()

    # --- 3. Alto Risco Detectado ---
    current_high_risk = db.query(func.count(ClinicalPrediction.id)).filter(
        ClinicalPrediction.stroke_risk.ilike('%Alto%'), # Usamos ilike para ser case-insensitive
        ClinicalPrediction.created_at >= start_of_current_month
    ).scalar()
    previous_high_risk = db.query(func.count(ClinicalPrediction.id)).filter(
        ClinicalPrediction.stroke_risk.ilike('%Alto%'),
        ClinicalPrediction.created_at >= start_of_previous_month,
        ClinicalPrediction.created_at < start_of_current_month
    ).scalar()
    total_high_risk = db.query(func.count(ClinicalPrediction.id)).filter(ClinicalPrediction.stroke_risk.ilike('%Alto%')).scalar()
    
    # --- 4. Casos Normais (Imagem) ---
    current_normal = db.query(func.count(ImageAnalysis.id)).filter(
        ImageAnalysis.predicted_class == 'Normal',
        ImageAnalysis.created_at >= start_of_current_month
    ).scalar()
    previous_normal = db.query(func.count(ImageAnalysis.id)).filter(
        ImageAnalysis.predicted_class == 'Normal',
        ImageAnalysis.created_at >= start_of_previous_month,
        ImageAnalysis.created_at < start_of_current_month
    ).scalar()
    total_normal = db.query(func.count(ImageAnalysis.id)).filter(ImageAnalysis.predicted_class == 'Normal').scalar()

    # --- Monta o objeto de resposta ---
    stats = DashboardStats(
        assessments_performed=StatCard(value=total_assessments, change_percent=_calculate_change_percent(current_assessments, previous_assessments)),
        images_analyzed=StatCard(value=total_images, change_percent=_calculate_change_percent(current_images, previous_images)),
        high_risk_detected=StatCard(value=total_high_risk, change_percent=_calculate_change_percent(current_high_risk, previous_high_risk)),
        normal_cases=StatCard(value=total_normal, change_percent=_calculate_change_percent(current_normal, previous_normal))
    )

    return stats
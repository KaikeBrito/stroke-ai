from utils.database import engine, Base
from configuration.logging_config import logger
from entities.user import User
from entities.clinical_prediction import ClinicalPrediction
from entities.image_analysis import ImageAnalysis
from entities.patient import Patient

def create_database_tables():
    """
    Conecta-se ao banco de dados e cria todas as tabelas
    definidas nos modelos que herdam da Base declarativa.
    """
    logger.info("Iniciando a criação das tabelas no banco de dados...")
    
    try:
        # O comando abaixo é a mágica do SQLAlchemy.
        # Ele inspeciona todos os filhos de 'Base' e cria as tabelas.
        Base.metadata.create_all(bind=engine)
        logger.info("✅ Tabelas criadas com sucesso!")
        logger.info("   - users")
        logger.info("   - clinical_predictions")
        logger.info("   - image_analyses")
        logger.info("   - patients")
    except Exception as e:
        logger.error(f"❌ Falha ao criar as tabelas. Erro: {e}", exc_info=True)

if __name__ == "__main__":
    create_database_tables()
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from configuration.app_config import DATABASE_URL

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def create_db_and_tables():
    """
    Cria todas as tabelas no banco de dados que herdam de 'Base'.
    Esta função é chamada uma vez quando a API arranca.
    """
    try:
        print("--- Verificando e criando tabelas do banco de dados... ---")
        from entities import user, patient, image_analysis, clinical_prediction 
        
        Base.metadata.create_all(bind=engine)
        print("--- Tabelas do banco de dados verificadas com sucesso. ---")
    except Exception as e:
        print(f"!!!!!! ERRO CRÍTICO AO CRIAR TABELAS: {e} !!!!!!")
        raise e

def get_db():
    """
    Função 'dependency' do FastAPI que fornece uma sessão de banco de dados
    para cada requisição e a fecha no final.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


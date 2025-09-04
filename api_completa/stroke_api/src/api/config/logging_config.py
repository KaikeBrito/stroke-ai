# api/logging_config.py
import logging
import sys

# Formato do log: [Data Hora] - NÍVEL - Módulo - Mensagem
LOG_FORMAT = "%(asctime)s - %(levelname)s - %(module)s - %(message)s"

# Configuração básica do logger
logging.basicConfig(
    level=logging.INFO,       # Nível mínimo de log a ser exibido (INFO, WARNING, ERROR)
    stream=sys.stdout,        # Envia o log para o terminal (saída padrão)
    format=LOG_FORMAT
)

# Cria uma instância do logger que pode ser importada em outros arquivos
logger = logging.getLogger(__name__)
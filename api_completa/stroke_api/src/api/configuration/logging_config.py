# config/logging_config.py
import logging
import sys

# Formato do log (pode manter o seu)
LOG_FORMAT = "%(asctime)s - %(levelname)s - %(module)s - %(message)s"
DATE_FORMAT = '%Y-%m-%d %H:%M:%S'

# =======================================================================
#               A SOLUÇÃO DEFINITIVA ESTÁ AQUI
# =======================================================================
# Define o nível de log para a biblioteca 'passlib' como ERROR.
# Isso fará com que ela ignore os avisos (WARNINGS), como o que você está vendo,
# mas ainda mostrará erros críticos, se ocorrerem.
logging.getLogger("passlib").setLevel(logging.ERROR)
# =======================================================================

# Configuração básica do logger para o resto da sua aplicação
logging.basicConfig(
    level=logging.INFO,
    stream=sys.stdout,
    format=LOG_FORMAT,
    datefmt=DATE_FORMAT,
)

# Cria uma instância do logger que você importa em outros arquivos
logger = logging.getLogger("StrokeAPILogger")
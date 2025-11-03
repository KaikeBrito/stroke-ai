import pytest
from unittest.mock import Mock, patch
from sqlalchemy.orm import Session

# Importa as funções a serem testadas
# Assumindo que o arquivo está em 'utils/database.py' e 'api' está no pythonpath
from utils.database import get_db, create_db_and_tables

# --- Testes para create_db_and_tables ---

@patch('utils.database.print')
@patch('utils.database.engine')
@patch('utils.database.Base')
def test_create_db_and_tables_success(mock_base, mock_engine, mock_print):
    """
    Testa o caminho feliz: 'create_all' é chamado com o engine correto
    e uma mensagem de sucesso é impressa.
    """
    # Arrange
    # Precisamos mockar o objeto 'metadata' dentro do 'Base'
    mock_metadata = Mock()
    mock_base.metadata = mock_metadata
    
    # Act
    create_db_and_tables()
    
    # Assert
    # 1. Verifica se a importação interna de entidades foi (implicitamente) bem-sucedida
    # 2. Verifica se 'create_all' foi chamado com o 'engine' correto
    mock_metadata.create_all.assert_called_once_with(bind=mock_engine)
    
    # 3. Verifica se a mensagem de sucesso foi impressa
    mock_print.assert_any_call("--- Tabelas do banco de dados verificadas com sucesso. ---")

@patch('utils.database.print')
@patch('utils.database.engine')
@patch('utils.database.Base')
def test_create_db_and_tables_failure(mock_base, mock_engine, mock_print):
    """
    Testa o caminho triste: se 'create_all' falhar, uma exceção
    é levantada e a mensagem de erro é impressa.
    """
    # Arrange
    test_exception = Exception("Conexão falhou")
    mock_metadata = Mock()
    mock_base.metadata = mock_metadata
    mock_metadata.create_all.side_effect = test_exception
    
    # Act & Assert
    # 1. Verifica se a exceção original foi re-levantada (raised)
    with pytest.raises(Exception) as exc_info:
        create_db_and_tables()
        
    assert exc_info.value == test_exception
    
    # 2. Verifica se a mensagem de erro foi impressa
    mock_print.assert_any_call(f"!!!!!! ERRO CRÍTICO AO CRIAR TABELAS: {test_exception} !!!!!!")


# --- Testes para get_db ---

@patch('utils.database.SessionLocal')
def test_get_db_lifecycle_success(mock_session_local):
    """
    Testa o ciclo de vida de 'get_db':
    1. Cria uma sessão.
    2. Cede (yields) a sessão.
    3. Fecha (close) a sessão no final.
    """
    # Arrange
    mock_db = Mock(spec=Session)
    mock_session_local.return_value = mock_db
    
    # Act
    # Simula como o FastAPI usa a dependência
    try:
        # 1. Inicia o gerador e obtém o valor cedido (yield)
        gen = get_db()
        db = next(gen)
        
        # 2. O código da rota (request) executaria aqui
        
        # 3. Simula o fim da requisição esgotando o gerador
        with pytest.raises(StopIteration):
            next(gen)
            
    except Exception:
        # Garante que o teste falhe se uma exceção inesperada ocorrer
        pytest.fail("O gerador 'get_db' levantou uma exceção inesperada.")
        
    # Assert
    mock_session_local.assert_called_once() # Verifica se a sessão foi criada
    assert db == mock_db # Verifica se a sessão correta foi cedida
    mock_db.close.assert_called_once() # Verifica se a sessão foi fechada

@patch('utils.database.SessionLocal')
def test_get_db_lifecycle_with_exception(mock_session_local):
    """
    Testa o 'finally' do 'get_db':
    Garante que 'db.close()' é chamado mesmo se ocorrer um erro
    enquanto a sessão está sendo usada (durante a requisição).
    """
    # Arrange
    mock_db = Mock(spec=Session)
    mock_session_local.return_value = mock_db
    
    # Act
    gen = get_db()
    
    # 1. Inicia o gerador e obtém a sessão
    db = next(gen)
    
    # 2. Simula um erro ocorrendo durante a requisição
    # Nós "lançamos" uma exceção para dentro do gerador
    with pytest.raises(RuntimeError) as exc_info:
        gen.throw(RuntimeError("Erro simulado na rota"))
        
    # Assert
    assert "Erro simulado na rota" in str(exc_info.value)
    mock_session_local.assert_called_once()
    assert db == mock_db
    # O assert mais importante: a sessão foi fechada mesmo com o erro?
    mock_db.close.assert_called_once()

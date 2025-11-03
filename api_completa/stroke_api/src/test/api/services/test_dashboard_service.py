import pytest
from unittest.mock import Mock, patch
from datetime import datetime, timezone
from freezegun import freeze_time

from sqlalchemy.orm import Session

from services.dashboard_service import get_dashboard_statistics, _calculate_change_percent
from schemas.schemas import StatCard, DashboardStats

@pytest.mark.parametrize("current, previous, expected", [
    (15, 10, 50.0),      # Aumento de 50%
    (5, 10, -50.0),     # Queda de 50%
    (10, 10, 0.0),      # Sem mudança
    (10, 0, 100.0),     # Mês anterior era 0, atual é > 0
    (0, 0, 0.0),        # Ambos 0
    (0, 10, -100.0),    # Atual é 0, anterior era > 0
    (1, 3, -66.67),     # Testando arredondamento
])
def test_calculate_change_percent(current, previous, expected):
    """
    Testa a função auxiliar de cálculo de percentual em vários cenários.
    """
    assert _calculate_change_percent(current, previous) == expected

# --- Testes para a função principal ---

@pytest.fixture
def mock_db_session():
    """
    Cria um fixture do Pytest que simula a sessão do DB
    e as cadeias de chamadas (query, filter, scalar).
    """
    # 1. Criar o mock principal da sessão
    session = Mock(spec=Session)

    # 2. Criar os mocks para a cadeia de chamadas
    mock_query = Mock()
    mock_filtered_query = Mock()

    # 3. Ligar os mocks:
    # db.query(...) retorna mock_query
    session.query.return_value = mock_query
    
    # mock_query.filter(...) retorna mock_filtered_query
    mock_query.filter.return_value = mock_filtered_query
    
    # mock_filtered_query.filter(...) retorna ele mesmo (para filtros encadeados)
    mock_filtered_query.filter.return_value = mock_filtered_query

    # 4. Expor os mocks para que os testes possam definir os 'side_effects'
    #    (os valores que 'scalar()' deve retornar)
    return session, mock_query, mock_filtered_query


# Usamos 'freezer' para fixar o tempo.
# Isso garante que 'start_of_current_month' e 'start_of_previous_month'
# sejam sempre os mesmos nos testes.
@freeze_time("2025-11-03T10:00:00+00:00")
def test_get_dashboard_statistics_happy_path(mock_db_session):
    """
    Testa o cenário feliz, onde há dados em ambos os meses.
    """
    # Arrange
    session, mock_query, mock_filtered_query = mock_db_session

    # Datas esperadas (baseado no @freeze_time)
    # start_of_current_month = 2025-11-01
    # start_of_previous_month = 2025-10-01

    # Definimos os valores que CADA chamada a .scalar() deve retornar,
    # NA ORDEM em que aparecem na função.

    # 8 chamadas usam .filter().scalar()
    mock_filtered_query.scalar.side_effect = [
        # 1. Assessments
        10,  # current_assessments
        8,   # previous_assessments
        # 2. Images
        20,  # current_images
        25,  # previous_images
        # 3. High Risk
        2,   # current_high_risk
        4,   # previous_high_risk
        # 4. Normal Cases
        15,  # current_normal
        10,  # previous_normal
    ]

    # 4 chamadas usam .query().scalar() (os totais)
    # Ajuste: Na verdade, total_high_risk e total_normal também usam filter.
    # Apenas total_assessments e total_images não usam.
    
    # Corrigindo a ordem com base no seu código:
    mock_filtered_query.scalar.side_effect = [
        10,  # 1. current_assessments
        8,   # 2. previous_assessments
        # (3. total_assessments é no mock_query.scalar)
        20,  # 4. current_images
        25,  # 5. previous_images
        # (6. total_images é no mock_query.scalar)
        2,   # 7. current_high_risk
        4,   # 8. previous_high_risk
        30,  # 9. total_high_risk
        15,  # 10. current_normal
        10,  # 11. previous_normal
        150  # 12. total_normal
    ]

    mock_query.scalar.side_effect = [
        100, # 3. total_assessments
        200  # 6. total_images
    ]

    # Act
    # Passamos a sessão mockada para a função
    result = get_dashboard_statistics(session)

    # Assert
    assert isinstance(result, DashboardStats)

    # 1. Assessments
    assert result.assessments_performed.value == 100
    assert result.assessments_performed.change_percent == 25.0  # (10-8)/8 * 100

    # 2. Images
    assert result.images_analyzed.value == 200
    assert result.images_analyzed.change_percent == -20.0 # (20-25)/25 * 100

    # 3. High Risk
    assert result.high_risk_detected.value == 30
    assert result.high_risk_detected.change_percent == -50.0 # (2-4)/4 * 100

    # 4. Normal Cases
    assert result.normal_cases.value == 150
    assert result.normal_cases.change_percent == 50.0  # (15-10)/10 * 100


@freeze_time("2025-11-03T10:00:00+00:00")
def test_get_dashboard_statistics_zero_previous_month(mock_db_session):
    """
    Testa o cenário onde não há dados no mês anterior (evitando divisão por zero).
    """
    # Arrange
    session, mock_query, mock_filtered_query = mock_db_session

    mock_filtered_query.scalar.side_effect = [
        # 1. Assessments
        10,  # current_assessments
        0,   # previous_assessments (!!!)
        # 2. Images
        20,  # current_images
        0,   # previous_images (!!!)
        # 3. High Risk
        2,   # current_high_risk
        0,   # previous_high_risk (!!!)
        # 4. Normal Cases
        0,   # current_normal (!!!)
        0,   # previous_normal (!!!)
    ]
    
    # Totais (não importam para este teste, mas precisam estar lá)
    mock_query.scalar.side_effect = [ 10, 20 ]
    
    # Precisamos adicionar os totais filtrados
    # Reordenando a lista de side_effect para mock_filtered_query
    mock_filtered_query.scalar.side_effect = [
        10, 0,  # Assessments
        20, 0,  # Images
        2, 0,   # High Risk
        5,      # total_high_risk
        0, 0,   # Normal Cases
        0       # total_normal
    ]
    mock_query.scalar.side_effect = [ 10, 20 ] # total_assessments, total_images

    # Act
    result = get_dashboard_statistics(session)

    # Assert
    # 1. Assessments: 10 atual, 0 anterior -> 100%
    assert result.assessments_performed.change_percent == 100.0

    # 2. Images: 20 atual, 0 anterior -> 100%
    assert result.images_analyzed.change_percent == 100.0

    # 3. High Risk: 2 atual, 0 anterior -> 100%
    assert result.high_risk_detected.change_percent == 100.0

    # 4. Normal Cases: 0 atual, 0 anterior -> 0%
    assert result.normal_cases.change_percent == 0.0
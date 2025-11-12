import pytest
from unittest.mock import patch, Mock, MagicMock, ANY
import numpy as np
from PIL import Image as PILImage
import io
import cv2 # Importamos apenas para type hinting, ele será mockado

# Assumindo que o nome do arquivo é image_processing_service.py
from services.image_processing_service import preprocess_image, get_visual_analysis

# --- Fixtures ---

@pytest.fixture
def dummy_image_bytes() -> bytes:
    """
    Cria uma imagem JPEG 10x10 vermelha, em memória, e retorna seus bytes.
    """
    img = PILImage.new('RGB', (10, 10), color='red')
    byte_arr = io.BytesIO()
    img.save(byte_arr, format='JPEG')
    return byte_arr.getvalue()

@pytest.fixture
def mock_model() -> Mock:
    """
    Cria um mock robusto de um tf.keras.Model.
    """
    model = Mock(name="MockKerasModel")
    prediction_array = np.array([[0.1, 0.9]])
    model.predict.return_value = prediction_array
    return model

# --- Testes para preprocess_image ---

@patch('services.image_processing_service.preprocess_input', autospec=True)
@patch('services.image_processing_service.Image', autospec=True)
def test_preprocess_image_happy_path(mock_pil_image_mod, mock_preprocess_input, dummy_image_bytes):
    # ... (Este teste já está passando) ...
    # Arrange
    mock_img = MagicMock()
    mock_img.mode = "RGB"
    mock_pil_image_mod.open.return_value = mock_img
    
    mock_processed_batch = np.random.rand(1, 260, 260, 3)
    mock_preprocess_input.return_value = mock_processed_batch
    
    # Act
    result = preprocess_image(dummy_image_bytes, 260, 260)
    
    # Assert
    mock_pil_image_mod.open.assert_called_once_with(ANY)
    mock_img.convert.assert_not_called()
    mock_img.resize.assert_called_once_with((260, 260))
    mock_preprocess_input.assert_called_once()
    assert result.shape == (1, 260, 260, 3)
    assert np.array_equal(result, mock_processed_batch)

@patch('services.image_processing_service.preprocess_input', autospec=True)
@patch('services.image_processing_service.Image', autospec=True)
def test_preprocess_image_converts_non_rgb(mock_pil_image_mod, mock_preprocess_input, dummy_image_bytes):
    # ... (Este teste já está passando) ...
    # Arrange
    mock_img = MagicMock()
    mock_img.mode = "RGBA"
    mock_img_rgb = MagicMock()
    mock_img.convert.return_value = mock_img_rgb
    
    mock_pil_image_mod.open.return_value = mock_img
    
    # Act
    preprocess_image(dummy_image_bytes, 260, 260)
    
    # Assert
    mock_img.convert.assert_called_once_with("RGB")
    mock_img_rgb.resize.assert_called_once_with((260, 260))

@patch('services.image_processing_service.Image', autospec=True)
def test_preprocess_image_handles_corrupt_image(mock_pil_image_mod, dummy_image_bytes):
    # ... (Este teste já está passando) ...
    # Arrange
    mock_pil_image_mod.open.side_effect = Exception("Imagem corrompida")
    
    # Act & Assert
    with pytest.raises(ValueError) as exc_info:
        preprocess_image(dummy_image_bytes, 260, 260)
    
    assert "Não foi possível processar a imagem. Erro: Imagem corrompida" in str(exc_info.value)

# --- Testes para get_visual_analysis ---

@patch('services.image_processing_service.logger', autospec=True)
@patch('services.image_processing_service.cv2', autospec=True)
@patch('services.image_processing_service.make_gradcam_heatmap_robust', autospec=True)
@patch('services.image_processing_service.preprocess_image', autospec=True)
def test_get_visual_analysis_happy_path(
    mock_preprocess, mock_make_gradcam, mock_cv2, mock_logger, 
    mock_model, dummy_image_bytes
):
    """
    Testa o caminho feliz completo de 'get_visual_analysis'.
    """
    # --- Arrange ---
    class_names = ["Sem_AVC", "Com_AVC"]
    mock_processed_image = np.random.rand(1, 260, 260, 3)
    mock_preprocess.return_value = mock_processed_image
    
    mock_heatmap = np.random.rand(8, 8)
    mock_make_gradcam.return_value = mock_heatmap

    mock_superimposed_img = np.zeros((260, 260, 3), dtype=np.uint8)
    mock_contour = np.array([[[10, 10]], [[10, 20]], [[20, 20]], [[20, 10]]])
    
    final_image_bytes_raw = b"bytes_da_imagem_final_jpg"
    mock_encoded_array = Mock(spec=np.ndarray)
    mock_encoded_array.tobytes.return_value = final_image_bytes_raw
    mock_cv2.imencode.return_value = (True, mock_encoded_array)

    mock_cv2.findContours.return_value = ([mock_contour], None)
    mock_cv2.addWeighted.return_value = mock_superimposed_img
    
    mock_cv2.contourArea.return_value = 100 

    # --- ✅ CORREÇÃO ADICIONADA AQUI ---
    # Adicionamos os mocks que faltavam para o np.percentile funcionar
    mock_heatmap_resized = np.uint8(np.random.rand(260, 260) * 255)
    mock_heatmap_blurred = np.uint8(np.random.rand(260, 260) * 255)
    mock_binary_mask = np.uint8(np.random.rand(260, 260) * 255)
    mock_cv2.resize.return_value = mock_heatmap_resized
    mock_cv2.GaussianBlur.return_value = mock_heatmap_blurred
    mock_cv2.threshold.return_value = (127, mock_binary_mask)
    # --- Fim da Correção ---

    # --- Act ---
    result = get_visual_analysis(mock_model, dummy_image_bytes, class_names)
    
    # --- Assert ---
    mock_logger.info.assert_any_call("Iniciando análise visual com a nova abordagem de Grad-CAM...")
    mock_preprocess.assert_called_once_with(dummy_image_bytes, 260, 260)
    mock_model.predict.assert_called_once_with(mock_processed_image, verbose=0)
    mock_make_gradcam.assert_called_once_with(mock_model, mock_processed_image, pred_index=1)
    
    mock_cv2.drawContours.assert_called_once() # Agora deve passar
    
    mock_cv2.putText.assert_called_with(
        mock_superimposed_img,
        "Pred: Com_AVC (0.90)",
        (10, 25),
        ANY, 0.7, (255, 255, 255), 2 
    )
    mock_cv2.imencode.assert_called_once_with('.jpg', mock_superimposed_img)
    mock_logger.info.assert_any_call("✅ Visualização Grad-CAM gerada com sucesso.")
    
    assert result == final_image_bytes_raw

@patch('services.image_processing_service.logger', autospec=True)
@patch('services.image_processing_service.cv2', autospec=True)
@patch('services.image_processing_service.make_gradcam_heatmap_robust', autospec=True)
@patch('services.image_processing_service.preprocess_image', autospec=True)
def test_get_visual_analysis_no_contours_found(
    mock_preprocess, mock_make_gradcam, mock_cv2, mock_logger, 
    mock_model, dummy_image_bytes
):
    # ... (Este teste já está passando) ...
    # --- Arrange ---
    mock_heatmap_resized = np.uint8(np.random.rand(260, 260) * 255)
    mock_heatmap_blurred = np.uint8(np.random.rand(260, 260) * 255)
    mock_binary_mask = np.uint8(np.random.rand(260, 260) * 255)
    mock_cv2.resize.return_value = mock_heatmap_resized
    mock_cv2.GaussianBlur.return_value = mock_heatmap_blurred
    mock_cv2.threshold.return_value = (127, mock_binary_mask)

    mock_encoded_array = Mock(spec=np.ndarray)
    mock_encoded_array.tobytes.return_value = b"some_bytes"
    mock_cv2.imencode.return_value = (True, mock_encoded_array)
    
    mock_cv2.findContours.return_value = ([], None) # Lista vazia!
    
    # --- Act ---
    get_visual_analysis(mock_model, dummy_image_bytes, ["A", "B"])
    
    # --- Assert ---
    mock_cv2.findContours.assert_called_once()
    mock_cv2.drawContours.assert_not_called() 

@patch('services.image_processing_service.logger', autospec=True)
@patch('services.image_processing_service.cv2', autospec=True)
@patch('services.image_processing_service.make_gradcam_heatmap_robust', autospec=True)
@patch('services.image_processing_service.preprocess_image', autospec=True)
def test_get_visual_analysis_handles_prediction_exception(
    mock_preprocess, mock_make_gradcam, mock_cv2, mock_logger, 
    mock_model, dummy_image_bytes
):
    # ... (Este teste já está passando) ...
    # --- Arrange ---
    error_message = "Falha na GPU!"
    mock_model.predict.side_effect = Exception(error_message)
    
    error_image_bytes_raw = b"bytes_da_imagem_de_erro_jpg"
    mock_encoded_array = Mock(spec=np.ndarray)
    mock_encoded_array.tobytes.return_value = error_image_bytes_raw
    mock_cv2.imencode.return_value = (True, mock_encoded_array)
    
    # --- Act ---
    result = get_visual_analysis(mock_model, dummy_image_bytes, ["A", "B"])

    # --- Assert ---
    mock_logger.error.assert_called_once()
    assert error_message in mock_logger.error.call_args[0][0]
    
    mock_cv2.putText.assert_called_with(
        ANY, # A imagem de erro criada com np.zeros
        "Erro ao gerar visualizacao",
        (10, 30),
        ANY, 0.5, (0, 0, 255), 1 
    )
    mock_cv2.imencode.assert_called_once_with('.jpg', ANY)
    
    assert result == error_image_bytes_raw
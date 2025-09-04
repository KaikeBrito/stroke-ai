# services/image_processing.py
import numpy as np
from PIL import Image
import io
import cv2
import tensorflow as tf
from tensorflow.keras.applications.efficientnet import preprocess_input
from config.logging_config import logger

def preprocess_image(image_bytes: bytes, target_width: int, target_height: int) -> np.ndarray:
    """Pré-processa a imagem em bytes para o formato exato esperado pelo modelo."""
    try:
        image = Image.open(io.BytesIO(image_bytes))
        if image.mode != "RGB":
            image = image.convert("RGB")
        image = image.resize((target_width, target_height))
        image_array = np.array(image)
        image_batch = np.expand_dims(image_array, axis=0)
        return preprocess_input(image_batch)
    except Exception as e:
        raise ValueError(f"Não foi possível processar a imagem. Erro: {e}")

def make_gradcam_heatmap_robust(model, processed_image, last_conv_layer_name="top_conv", pred_index=None):
    """
    Gera o heatmap Grad-CAM de forma robusta, sem criar um novo modelo.
    """
    base_model = model.get_layer('efficientnetb2')
    conv_layer_output_model = tf.keras.Model(base_model.inputs, base_model.get_layer(last_conv_layer_name).output)

    classifier_input = tf.keras.Input(shape=base_model.output.shape[1:])
    x = model.get_layer('global_average_pooling2d')(classifier_input)
    x = model.get_layer('dense')(x)
    x = model.get_layer('dense_1')(x)
    classifier_model = tf.keras.Model(classifier_input, x)

    with tf.GradientTape() as tape:
        conv_outputs = base_model(processed_image)
        tape.watch(conv_outputs)
        preds = classifier_model(conv_outputs)
        if pred_index is None:
            pred_index = tf.argmax(preds[0])
        class_channel = preds[:, pred_index]

    grads = tape.gradient(class_channel, conv_outputs)
    
    pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2))
    conv_outputs = conv_outputs[0]
    heatmap = conv_outputs @ pooled_grads[..., tf.newaxis]
    heatmap = tf.squeeze(heatmap)
    heatmap = tf.maximum(heatmap, 0)
    max_val = tf.math.reduce_max(heatmap, axis=None)
    if max_val > 0:
        heatmap /= max_val
    return heatmap.numpy()

def get_visual_analysis(model, original_image_bytes, class_names, target_size=(260, 260)):
    """
    Executa a pipeline completa de predição e visualização Grad-CAM.
    """
    try:
        logger.info("Iniciando análise visual com a nova abordagem de Grad-CAM...")
        processed_image = preprocess_image(original_image_bytes, target_size[0], target_size[1])
        
        prediction = model.predict(processed_image, verbose=0)
        prediction_array = prediction[0]
        predicted_index = np.argmax(prediction_array)
        confidence = float(prediction_array[predicted_index])
        predicted_class = class_names[predicted_index]
        prediction_text = f"Pred: {predicted_class} ({confidence:.2f})"
        
        heatmap = make_gradcam_heatmap_robust(model, processed_image, pred_index=predicted_index)
        
        heatmap_uint8 = np.uint8(255 * cv2.resize(heatmap, target_size))
        
        heatmap_blurred = cv2.GaussianBlur(heatmap_uint8, (15, 15), 0)
        threshold_value = np.percentile(heatmap_blurred, 95)
        _, binary_mask = cv2.threshold(heatmap_blurred, threshold_value, 255, cv2.THRESH_BINARY)
        contours, _ = cv2.findContours(binary_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        main_contour = max(contours, key=cv2.contourArea) if contours else None

        img_array = np.frombuffer(original_image_bytes, np.uint8)
        original_img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
        original_img = cv2.resize(original_img, target_size)
        heatmap_colorized = cv2.applyColorMap(heatmap_uint8, cv2.COLORMAP_JET)
        superimposed_img = cv2.addWeighted(original_img, 0.6, heatmap_colorized, 0.4, 0)
        
        if main_contour is not None and len(main_contour) > 0:
            cv2.drawContours(superimposed_img, [main_contour], -1, (0, 255, 0), 2)

        cv2.putText(superimposed_img, prediction_text, (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        _, img_encoded = cv2.imencode('.jpg', superimposed_img)
        logger.info("✅ Visualização Grad-CAM gerada com sucesso.")
        return img_encoded.tobytes()

    except Exception as e:
        logger.error(f"❌ Falha crítica na geração da visualização Grad-CAM: {e}", exc_info=True)
        error_img = np.zeros((target_size[0], target_size[1], 3), dtype=np.uint8)
        cv2.putText(error_img, "Erro ao gerar visualizacao", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)
        _, img_encoded = cv2.imencode('.jpg', error_img)
        return img_encoded.tobytes()
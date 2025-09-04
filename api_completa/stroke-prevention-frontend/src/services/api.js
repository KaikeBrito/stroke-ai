import axios from 'axios';

// Configuração base da API
const API_BASE_URL = 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Interceptor para tratamento de erros
api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('Erro na API:', error);
    return Promise.reject(error);
  }
);

// Serviços da API
export const apiService = {
  // Verificar saúde da API
  async checkHealth() {
    try {
      const response = await api.get('/health');
      return response.data;
    } catch (error) {
      throw new Error('Erro ao verificar status da API');
    }
  },

  // Obter features esperadas
  async getFeatures() {
    try {
      const response = await api.get('/features');
      return response.data;
    } catch (error) {
      throw new Error('Erro ao obter features da API');
    }
  },

  // Predição de risco de AVC
  async predictStrokeRisk(patientData) {
    try {
      const response = await api.post('/predict', patientData);
      return response.data;
    } catch (error) {
      if (error.response?.data?.detail) {
        throw new Error(error.response.data.detail);
      }
      throw new Error('Erro ao realizar predição de risco');
    }
  },

  // Detecção de AVC por imagem
  async detectStrokeFromImage(imageFile) {
    try {
      const formData = new FormData();
      formData.append('file', imageFile);

      const response = await api.post('/detection/image', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      return response.data;
    } catch (error) {
      if (error.response?.data?.detail) {
        throw new Error(error.response.data.detail);
      }
      throw new Error('Erro ao analisar imagem');
    }
  },

      // NOVA FUNÇÃO para visualização Grad-CAM
   async visualizeDetection(imageFile) {
     try {
      const formData = new FormData();
      formData.append('file', imageFile);

      const response = await api.post('/detection/image/visualize', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
        responseType: 'blob',
      });
      return response.data;
    } catch (error) {
      if (error.response?.data?.detail) {
        throw new Error(error.response.data.detail);
      }
    throw new Error('Erro ao gerar visualização');
    }
  },
};

export default api;


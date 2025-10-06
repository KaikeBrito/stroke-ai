import axios from 'axios';

// Configuração base da API
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Interceptor para anexar o token JWT a todas as requisições, se existir
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('authToken');
    if (token) {
      config.headers['Authorization'] = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Interceptor para tratamento de erros
api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('Erro na API:', error.response?.data || error);

    let finalErrorMessage = 'Ocorreu um erro desconhecido na comunicação com o servidor.';
    const detail = error.response?.data?.detail;

    if (detail) {
      if (Array.isArray(detail)) {
        finalErrorMessage = detail
          .map(err => `${err.msg} (campo: ${err.loc.slice(1).join(' > ')})`)
          .join('; ');
      } else {
        finalErrorMessage = detail;
      }
    } else if (error.message) {
      finalErrorMessage = error.message;
    }
    return Promise.reject(new Error(finalErrorMessage));
  }
);


// Serviços da API
export const apiService = {

// --- SERVIÇOS DE AUTENTICAÇÃO E USUÁRIOS ---
 async register(userData) {
    const response = await api.post('/auth/register', userData, {
      headers: { 'Content-Type': 'application/json' },
    });
    return response.data;
  },

  async login(username, password) {
    const response = await api.post('/auth/login', { username, password }, {
      headers: { 'Content-Type': 'application/json' },
    });
    if (response.data && response.data.access_token) {
      return response.data.access_token;
    }
    throw new Error('Resposta de login inválida da API.');
  },

  async verifyEmail(token) {
    const response = await api.get(`/auth/verify-email?token=${token}`);
    return response.data;
  },
  
  async getCurrentUser() {
    const response = await api.get('/auth/me'); 
    return response.data;
  },  

  async forgotPassword(email) {
    const response = await api.post('/auth/forgot-password', { email });
    return response.data;
  },

  async resetPassword(token, new_password) {
    const response = await api.post('/auth/reset-password', { token, new_password });
    return response.data;
  },

  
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
  async detectStrokeFromImage(patientInfo, imageFile) {
    try {
      const formData = new FormData();
      formData.append('full_name', patientInfo.full_name);
      formData.append('date_of_birth', patientInfo.date_of_birth);
      formData.append('medical_record_number', patientInfo.medical_record_number);
      formData.append('cpf', patientInfo.cpf);

      // Adiciona o arquivo de imagem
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

   // --- SERVIÇOS DE MONITORAMENTO E HISTÓRICO ---
  async getDashboardStats() {
    const response = await api.get('/dashboard/statistics');
    return response.data;
  },

  async saveClinicalPrediction(patientInfo, predictionInfo) {
    const requestBody = {
      patient_info: patientInfo,
      prediction_info: predictionInfo,
    };
    const response = await api.post('/history/clinical', requestBody);
    return response.data;
  },

  async saveImageAnalysis(patientInfo, analysisInfo) {
    const requestBody = {
      patient_info: patientInfo,
      analysis_info: analysisInfo,
    };
    const response = await api.post('/history/image', requestBody);
    return response.data;
  },
  
  async getAnalysisHistory() {
    const response = await api.get('/history/image/all');
    return response.data;
  },

  async searchPatients(query) {
    if (!query || query.length < 2) return [];
    const response = await api.get(`/patients/search?query=${query}`);
    return response.data;
  },

  async getHistoryForPatient(patientId) {
    const response = await api.get(`/history/patient/${patientId}`);
    return response.data;
  },

  async getClinicalHistoryForPatient(patientId) {
    const response = await api.get(`/history/clinical/patient/${patientId}`);
    return response.data;
  },

  async downloadPatientReport(patientId) {
    const response = await api.get(`/patient/${patientId}`, {
      responseType: 'blob', 
    });
    
    const url = window.URL.createObjectURL(new Blob([response.data], { type: 'application/pdf' }));
    const link = document.createElement('a');
    link.href = url;
    const filename = `Relatorio_Paciente_${patientId}.pdf`;
    link.setAttribute('download', filename);
    document.body.appendChild(link);
    link.click();
    
    link.remove();
    window.URL.revokeObjectURL(url);
  },
  
};

export default api;


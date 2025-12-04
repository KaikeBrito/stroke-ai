// Tipos para os dados do paciente
export const PatientData = {
  gender: '', // 'male', 'female', 'other'
  age: 0,
  hypertension: 0, // 0 ou 1
  heart_disease: 0, // 0 ou 1
  ever_married: '', // 'Yes' ou 'No'
  work_type: '', // 'private', 'self-employed', 'govt_job', 'children', 'never_worked'
  residence_type: '', // 'Urban' ou 'Rural'
  avg_glucose_level: 0,
  bmi: null, // pode ser null
  smoking_status: '' // 'formerly smoked', 'never smoked', 'smokes', 'unknown'
};

// Tipos para fatores de risco
export const RiskFactor = {
  feature: '',
  impact: 0
};

export const RiskFactorsResponse = {
  positive_contributors: [], // Array de RiskFactor
  negative_contributors: [] // Array de RiskFactor
};

// Resposta da predição
export const PredictionResponse = {
  stroke_probability: 0,
  stroke_risk: '',
  prediction: 0,
  risk_factors: RiskFactorsResponse
};

// Resposta da detecção por imagem
export const ImagePredictionResponse = {
  predicted_class: '',
  confidence: 0,
  all_probabilities: {}, // Objeto com probabilidades para cada classe
  has_stroke: false,
  stroke_type: ''
};

// Status de saúde da API
export const HealthStatus = {
  status: '',
  model_loaded: false,
  features_loaded: false,
  preprocessors_loaded: {
    scaler: false,
    imputer: false,
    encoder: false,
    explainer: false
  }
};

// Opções para os campos do formulário
export const GENDER_OPTIONS = [
  { value: 'male', label: 'Masculino' },
  { value: 'female', label: 'Feminino' },
  //{ value: 'other', label: 'Outro' }
];

export const WORK_TYPE_OPTIONS = [
  { value: 'private', label: 'Setor Privado' },
  { value: 'self-employed', label: 'Autônomo' },
  { value: 'govt_job', label: 'Funcionário Público' },
  { value: 'children', label: 'Criança' },
  { value: 'never_worked', label: 'Nunca Trabalhou' }
];

export const RESIDENCE_TYPE_OPTIONS = [
  { value: 'Urban', label: 'Urbana' },
  { value: 'Rural', label: 'Rural' }
];

export const SMOKING_STATUS_OPTIONS = [
  { value: 'never smoked', label: 'Nunca Fumou' },
  { value: 'formerly smoked', label: 'Ex-fumante' },
  { value: 'smokes', label: 'Fumante' },
  { value: 'unknown', label: 'Desconhecido' }
];

export const EVER_MARRIED_OPTIONS = [
  { value: 'Yes', label: 'Sim' },
  { value: 'No', label: 'Não' }
];

export const BOOLEAN_OPTIONS = [
  { value: 0, label: 'Não' },
  { value: 1, label: 'Sim' }
];


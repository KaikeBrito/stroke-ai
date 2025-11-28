import { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { LoadingSpinner } from '../components/ui/LoadingSpinner';
import { StatusBadge } from '../components/ui/StatusBadge';
import { Progress } from '../components/ui/progress';
import { AlertTriangle, CheckCircle, TrendingUp, TrendingDown, User as UserIcon, X } from 'lucide-react';
import { apiService } from '../services/apiService';
import {
  GENDER_OPTIONS,
  WORK_TYPE_OPTIONS,
  RESIDENCE_TYPE_OPTIONS,
  SMOKING_STATUS_OPTIONS,
  EVER_MARRIED_OPTIONS,
  BOOLEAN_OPTIONS
} from '../types/api';

const initialState = {
  full_name: '', date_of_birth: '', medical_record_number: '', age: '',
  gender: '', hypertension: '', heart_disease: '', ever_married: '',
  work_type: '', residence_type: '', avg_glucose_level: '',
  bmi: '', smoking_status: '', cpf: ''
};

// Função auxiliar para calcular a idade a partir da data de nascimento
const calculateAge = (dobString) => {
  if (!dobString) return null;
  const birthDate = new Date(dobString);
  const today = new Date();
  let age = today.getFullYear() - birthDate.getFullYear();
  const monthDifference = today.getMonth() - birthDate.getMonth();
  if (monthDifference < 0 || (monthDifference === 0 && today.getDate() < birthDate.getDate())) {
    age--;
  }
  return age;
};

export function RiskAssessment() {
  const [formData, setFormData] = useState(initialState);
  const [formMode, setFormMode] = useState('search');
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [isPatientSelected, setIsPatientSelected] = useState(false);
  
  const [isLoading, setIsLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  // << LÓGICA DE BUSCA ADAPTADA DO ANALYSIS-HISTORY >>
  useEffect(() => {
    if (searchQuery.length < 2 || isPatientSelected) {
      setSearchResults([]);
      return;
    }
    const debounceTimeout = setTimeout(async () => {
      setIsLoading(true);
      setError(null);
      try {
        const results = await apiService.searchPatients(searchQuery);
        setSearchResults(results);
      } catch (err) {
        setError("Falha ao buscar pacientes: " + err.message); 
      } finally {
        setIsLoading(false);
      }
    }, 500);

    return () => clearTimeout(debounceTimeout);
  }, [searchQuery, isPatientSelected]);

  const handleInputChange = (field, value) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  // Função otimizada para preencher o formulário com os dados já buscados
  const handleSelectPatient = (patient) => {
    console.log("Paciente selecionado:", patient); 

    const age = calculateAge(patient.date_of_birth);

    const newFormData = {
      ...initialState,
      full_name: patient.full_name || '',
      date_of_birth: patient.date_of_birth || '', 
      medical_record_number: patient.medical_record_number || '',
      age: age || '',
      cpf: patient.cpf || '',
      gender: patient.gender || '',
      hypertension: patient.hypertension !== undefined ? String(patient.hypertension) : '',
      heart_disease: patient.heart_disease !== undefined ? String(patient.heart_disease) : '',
      ever_married: patient.ever_married || '',
      work_type: patient.work_type || '',
      residence_type: patient.residence_type || '',
      avg_glucose_level: patient.avg_glucose_level || '',
      bmi: patient.bmi || '',
      smoking_status: patient.smoking_status || '',
    };
    
    setFormData(newFormData);
    setIsPatientSelected(true);
    setSearchResults([]);
    setSearchQuery('');
  };

  const resetPatientSelection = () => {
    setIsPatientSelected(false);
    setFormData(prev => ({
        ...prev,
        full_name: '', date_of_birth: '', medical_record_number: '', age: '',
    }));
  };

  const toggleFormMode = () => {
    setFormMode(prevMode => (prevMode === 'search' ? 'manual' : 'search'));
    resetForm();
  };
  
  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsLoading(true);
    setError(null);
    setResult(null);

    try {
      const requestData = {
        patient_info: { full_name: formData.full_name, date_of_birth: formData.date_of_birth, medical_record_number: formData.medical_record_number, cpf: formData.cpf },
        clinical_data: {
          gender: formData.gender, hypertension: parseInt(formData.hypertension), heart_disease: parseInt(formData.heart_disease),
          ever_married: formData.ever_married, work_type: formData.work_type, residence_type: formData.residence_type,
          avg_glucose_level: parseFloat(formData.avg_glucose_level), bmi: formData.bmi ? parseFloat(formData.bmi) : null,
          smoking_status: formData.smoking_status,
        }
      };
      const predictionResult = await apiService.predictStrokeRisk(requestData);
      setResult(predictionResult);

    } catch (err) {
      setError(err.message);
    } finally {
      setIsLoading(false);
    }
  };

  const resetForm = () => {
    setFormData(initialState);
    setResult(null);
    setError(null);
    setIsPatientSelected(false);
    setSearchQuery('');
  };

  const getRiskColor = (probability) => {
    if (probability >= 0.7) return 'text-red-600';
    if (probability >= 0.3) return 'text-yellow-600';
    return 'text-green-600';
  };

  const getRiskBadgeStatus = (risk) => {
    if (risk === 'Alto Risco') {
      return 'bg-red-100 text-red-700 dark:bg-red-900/40 dark:text-red-300';
    }
    return 'bg-green-100 text-green-700 dark:bg-green-900/40 dark:text-green-300';
  };

  return (
    <div className="space-y-8">
      {/* Cabeçalho */}
      <div>
        <h1 className="text-3xl font-bold text-foreground">Avaliação de Risco de AVC</h1>
        <p className="text-muted-foreground mt-2">
          Busque um paciente ou preencha os dados para avaliar o risco de acidente vascular cerebral.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-[3fr_2fr] gap-8">
        {/* Formulário */}
        <Card>
          <CardHeader>
            <CardTitle>Dados do Paciente e Clínicos</CardTitle>
            <CardDescription>
              {formMode === 'search' 
                ? 'Busque por um paciente para preencher os dados automaticamente.'
                : 'Preencha os dados abaixo para um novo paciente.'}
            </CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="space-y-4">
              
              {/* Seção de Identificação Dinâmica */}
              <div className="space-y-2 p-4 border rounded-lg bg-gray-50 dark:bg-gray-800 relative">
                 <div className="flex flex-wrap sm:flex-row sm:items-center sm:justify-between mb-2">
                    <h3 className="font-semibold text-lg flex items-center gap-2">
                      <UserIcon className="h-5 w-5"/>
                      Identificação do Paciente
                    </h3>
                    <Button type="button" variant="link" className="text-sm" onClick={toggleFormMode}>
                      {formMode === 'search' ? 'Ou, Cadastrar Manualmente' : 'Ou, Buscar Paciente'}
                    </Button>
                </div>

                {formMode === 'search' ? (
                  <div>
                    {!isPatientSelected ? (
                      <div className="space-y-2">
                        <Label htmlFor="search_patient">Buscar Paciente *</Label>
                        <Input id="search_patient" placeholder="Digite o nome ou nº do prontuário..." value={searchQuery} onChange={(e) => setSearchQuery(e.target.value)} />
                        {searchResults.length > 0 && (
                          <div className="absolute z-10 w-full bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-md mt-1 shadow-lg max-h-60 overflow-y-auto">
                            <ul>
                              {searchResults.map((patient) => (
                                <li key={patient.medical_record_number} className="p-3 hover:bg-gray-100 dark:hover:bg-gray-800 cursor-pointer" onClick={() => handleSelectPatient(patient)}>
                                  <p className="font-semibold">{patient.full_name}</p>
                                  <p className="text-sm text-muted-foreground">{patient.cpf}</p>
                                  <p className="text-sm text-muted-foreground">MRN: {patient.medical_record_number}</p>
                                </li>
                              ))}
                            </ul>
                          </div>
                        )}
                      </div>
                    ) : (
                      // --- VISUALIZAÇÃO DO PACIENTE SELECIONADO (COM IDADE) ---
                      <div className="space-y-2">
                        <div>
                          <Label>Nome Completo</Label>
                          <Input value={formData.full_name} disabled />
                        </div>
                        <div>
                          <Label>CPF</Label>
                          <Input value={formData.cpf} disabled />
                        </div>
                         <div>
                          <Label>Nº do Prontuário (MRN)</Label>
                          <Input value={formData.medical_record_number} disabled />
                        </div>
                        <div>
                          <Label>Idade</Label>
                          <Input value={formData.age ? `${formData.age} anos` : 'Não informada'} disabled />
                        </div>
                         <Button variant="outline" size="sm" onClick={resetPatientSelection} className="mt-2">
                            <X className="h-4 w-4 mr-2" />
                            Buscar Outro Paciente
                        </Button>
                      </div>
                    )}
                  </div>
                ) : (
                  // --- MODO DE CADASTRO MANUAL (COM DATA DE NASCIMENTO) ---
                  <div className="space-y-6">
                    <div className="space-y-3"> 
                      <Label htmlFor="full_name">Nome Completo *</Label>
                      <Input id="full_name" placeholder="Nome do novo paciente" value={formData.full_name} onChange={(e) => handleInputChange('full_name', e.target.value)} required />
                    </div>
                    <div className="space-y-3">
                      <Label htmlFor="date_of_birth_manual">Data de Nascimento *</Label>
                      <Input id="date_of_birth_manual" type="date" value={formData.date_of_birth} onChange={(e) => handleInputChange('date_of_birth', e.target.value)} required />
                    </div>
                    <div className="space-y-3">
                    <Label htmlFor="cpf">CPF *</Label>
                    <Input id="cpf" placeholder="000.000.000-00" value={formData.cpf} onChange={(e) => handleInputChange('cpf', e.target.value)} required />
                  </div>
                    <div className="space-y-3">
                      <Label htmlFor="medical_record_number_manual">Nº do Prontuário (MRN) *</Label>
                      <Input id="medical_record_number_manual" placeholder="Identificador único do paciente" value={formData.medical_record_number} onChange={(e) => handleInputChange('medical_record_number', e.target.value)} required />
                    </div>
                  </div>
                )}
              </div>

              {/* Campos Clínicos */}
              <div className="space-y-2"><Label>Gênero *</Label><Select value={formData.gender} onValueChange={(value) => handleInputChange('gender', value)}><SelectTrigger><SelectValue placeholder="Selecione o gênero" /></SelectTrigger><SelectContent>{GENDER_OPTIONS.map(option => <SelectItem key={option.value} value={option.value}>{option.label}</SelectItem>)}</SelectContent></Select></div>
              <div className="space-y-2"><Label>Hipertensão *</Label><Select value={formData.hypertension} onValueChange={(value) => handleInputChange('hypertension', value)}><SelectTrigger><SelectValue placeholder="Possui hipertensão?" /></SelectTrigger><SelectContent>{BOOLEAN_OPTIONS.map(option => <SelectItem key={option.value} value={option.value.toString()}>{option.label}</SelectItem>)}</SelectContent></Select></div>
              <div className="space-y-2"><Label>Doença Cardíaca *</Label><Select value={formData.heart_disease} onValueChange={(value) => handleInputChange('heart_disease', value)}><SelectTrigger><SelectValue placeholder="Possui doença cardíaca?" /></SelectTrigger><SelectContent>{BOOLEAN_OPTIONS.map(option => <SelectItem key={option.value} value={option.value.toString()}>{option.label}</SelectItem>)}</SelectContent></Select></div>
              <div className="space-y-2"><Label>Já foi casado(a)? *</Label><Select value={formData.ever_married} onValueChange={(value) => handleInputChange('ever_married', value)}><SelectTrigger><SelectValue placeholder="Selecione" /></SelectTrigger><SelectContent>{EVER_MARRIED_OPTIONS.map(option => <SelectItem key={option.value} value={option.value}>{option.label}</SelectItem>)}</SelectContent></Select></div>
              <div className="space-y-2"><Label>Tipo de Trabalho *</Label><Select value={formData.work_type} onValueChange={(value) => handleInputChange('work_type', value)}><SelectTrigger><SelectValue placeholder="Selecione o tipo de trabalho" /></SelectTrigger><SelectContent>{WORK_TYPE_OPTIONS.map(option => <SelectItem key={option.value} value={option.value}>{option.label}</SelectItem>)}</SelectContent></Select></div>
              <div className="space-y-2"><Label>Tipo de Residência *</Label><Select value={formData.residence_type} onValueChange={(value) => handleInputChange('residence_type', value)}><SelectTrigger><SelectValue placeholder="Selecione" /></SelectTrigger><SelectContent>{RESIDENCE_TYPE_OPTIONS.map(option => <SelectItem key={option.value} value={option.value}>{option.label}</SelectItem>)}</SelectContent></Select></div>
              <div className="space-y-2"><Label>Nível Médio de Glicose (mg/dL) *</Label><Input type="number" step="0.01" placeholder="Ex: 95.5" value={formData.avg_glucose_level} onChange={(e) => handleInputChange('avg_glucose_level', e.target.value)} required /></div>
              <div className="space-y-2"><Label>IMC (Índice de Massa Corporal)</Label><Input type="number" step="0.1" placeholder="Ex: 25.3 (opcional)" value={formData.bmi} onChange={(e) => handleInputChange('bmi', e.target.value)} /></div>
              <div className="space-y-2"><Label>Status de Fumante *</Label><Select value={formData.smoking_status} onValueChange={(value) => handleInputChange('smoking_status', value)}><SelectTrigger><SelectValue placeholder="Selecione o status" /></SelectTrigger><SelectContent>{SMOKING_STATUS_OPTIONS.map(option => <SelectItem key={option.value} value={option.value}>{option.label}</SelectItem>)}</SelectContent></Select></div>

              
              <div className="flex gap-3 pt-4">
                <Button type="submit" disabled={isLoading} className="flex-1">
                  {isLoading ? <><LoadingSpinner size="sm" className="mr-2" /> Analisando...</> : 'Avaliar Risco'}
                </Button>
                <Button type="button" variant="outline" onClick={resetForm}> Limpar </Button>
              </div>
            </form>
          </CardContent>
        </Card>

        {/* Coluna de Resultado */}
        <div className="space-y-6">
          {error && (
            <Card className="border-red-200 bg-red-50">
              <CardHeader>
                <CardTitle className="text-red-800 flex items-center gap-2">
                  <AlertTriangle className="h-5 w-5" />
                  Erro na Avaliação
                </CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-red-700">{error}</p>
              </CardContent>
            </Card>
          )}

          {result && (
            <>
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    {result.stroke_risk === 'Alto Risco' ? (
                      <AlertTriangle className="h-5 w-5 text-red-500" />
                    ) : (
                      <CheckCircle className="h-5 w-5 text-green-500" />
                    )}
                    Resultado da Avaliação
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="text-center">
                    <StatusBadge status={getRiskBadgeStatus(result.stroke_risk)}>
                      {result.stroke_risk}
                    </StatusBadge>
                    <div className={`text-3xl font-bold mt-2 ${getRiskColor(result.stroke_probability)}`}>
                      {(result.stroke_probability * 100).toFixed(1)}%
                    </div>
                    <p className="text-muted-foreground">Probabilidade de AVC</p>
                  </div>
                  <Progress value={result.stroke_probability * 100} className="h-3" />
                  <div className="mt-4 pt-4 border-t border-gray-200">
                    <h3 className="text-lg font-semibold mb-2">Informações do Paciente</h3>
                    <p><strong>Nome:</strong> {result.patient.full_name}</p>
                    <p><strong>MRN:</strong> {result.patient.medical_record_number}</p>
                  </div>
                </CardContent>
              </Card>

              {result.risk_factors && (
                <Card>
                  <CardHeader>
                    <CardTitle>Análise de Fatores de Risco</CardTitle>
                    <CardDescription>
                      Fatores que contribuem para o resultado da avaliação
                    </CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    {result.risk_factors.positive_contributors?.length > 0 && (
                      <div>
                        <h4 className="font-medium text-red-700 dark:text-red-300 flex items-center gap-2 mb-2">
                          <TrendingUp className="h-4 w-4" /> Fatores que Aumentam o Risco
                        </h4>
                        <div className="space-y-2">
                          {result.risk_factors.positive_contributors.map((factor, index) => (
                            <div key={index} className="flex justify-between items-center p-2 rounded bg-red-50 dark:bg-red-900/30 ">
                              <span className="text-sm text-foreground">{factor.feature}</span>
                              <span className="text-sm font-medium text-red-600 dark:text-red-300">+{factor.impact.toFixed(3)}</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                    {result.risk_factors.negative_contributors?.length > 0 && (
                       <div>
                        <h4 className="font-medium text-green-700 dark:text-green-300 flex items-center gap-2 mb-2">
                          <TrendingDown className="h-4 w-4" /> Fatores que Diminuem o Risco
                        </h4>
                        <div className="space-y-2">
                          {result.risk_factors.negative_contributors.map((factor, index) => (
                            <div key={index} className="flex justify-between items-center p-2 rounded bg-green-50 dark:bg-green-900/30 ">
                              <span className="text-sm text-foreground">{factor.feature}</span>
                              <span className="text-sm font-medium text-green-700 dark:text-green-300">{factor.impact.toFixed(3)}</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                  </CardContent>
                </Card>
              )}
              
              <Card className="border-blue-200 bg-blue-50">
                <CardHeader><CardTitle className="text-blue-800">Recomendações</CardTitle></CardHeader>
                <CardContent className="text-blue-700">
                  <ul className="space-y-2 text-sm">
                    {result.stroke_risk === 'Alto Risco' ? (
                      <>
                        <li>• Consulte um médico imediatamente para avaliação detalhada</li>
                        <li>• Monitore regularmente a pressão arterial e glicose</li>
                        <li>• Adote um estilo de vida saudável com exercícios regulares</li>
                      </>
                    ) : (
                      <>
                        <li>• Mantenha os hábitos saudáveis atuais</li>
                        <li>• Realize check-ups médicos regulares</li>
                        <li>• Continue monitorando os fatores de risco</li>
                      </>
                    )}
                  </ul>
                </CardContent>
              </Card>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
import { useState } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { LoadingSpinner } from '../components/ui/LoadingSpinner';
import { StatusBadge } from '../components/ui/StatusBadge';
import { Progress } from '../components/ui/progress';
import { AlertTriangle, CheckCircle, TrendingUp, TrendingDown } from 'lucide-react';
import { apiService } from '../services/api';
import { 
  GENDER_OPTIONS, 
  WORK_TYPE_OPTIONS, 
  RESIDENCE_TYPE_OPTIONS, 
  SMOKING_STATUS_OPTIONS, 
  EVER_MARRIED_OPTIONS, 
  BOOLEAN_OPTIONS 
} from '../types/api';

export function RiskAssessment() {
  const [formData, setFormData] = useState({
    gender: '',
    age: '',
    hypertension: '',
    heart_disease: '',
    ever_married: '',
    work_type: '',
    residence_type: '',
    avg_glucose_level: '',
    bmi: '',
    smoking_status: ''
  });

  const [isLoading, setIsLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleInputChange = (field, value) => {
    setFormData(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsLoading(true);
    setError(null);

    try {
      // Converter dados para o formato esperado pela API
      const apiData = {
        ...formData,
        age: parseFloat(formData.age),
        hypertension: parseInt(formData.hypertension),
        heart_disease: parseInt(formData.heart_disease),
        avg_glucose_level: parseFloat(formData.avg_glucose_level),
        bmi: formData.bmi ? parseFloat(formData.bmi) : null
      };

      const response = await apiService.predictStrokeRisk(apiData);
      setResult(response);
    } catch (err) {
      setError(err.message);
    } finally {
      setIsLoading(false);
    }
  };

  const resetForm = () => {
    setFormData({
      gender: '',
      age: '',
      hypertension: '',
      heart_disease: '',
      ever_married: '',
      work_type: '',
      residence_type: '',
      avg_glucose_level: '',
      bmi: '',
      smoking_status: ''
    });
    setResult(null);
    setError(null);
  };

  const getRiskColor = (probability) => {
    if (probability >= 0.7) return 'text-red-600';
    if (probability >= 0.3) return 'text-yellow-600';
    return 'text-green-600';
  };

  const getRiskBadgeStatus = (risk) => {
    return risk === 'Alto Risco' ? 'error' : 'success';
  };

  return (
    <div className="space-y-8">
      {/* Cabeçalho */}
      <div>
        <h1 className="text-3xl font-bold text-foreground">Avaliação de Risco de AVC</h1>
        <p className="text-muted-foreground mt-2">
          Preencha os dados do paciente para avaliar o risco de acidente vascular cerebral
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Formulário */}
        <Card>
          <CardHeader>
            <CardTitle>Dados do Paciente</CardTitle>
            <CardDescription>
              Preencha todos os campos obrigatórios para uma avaliação precisa
            </CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="space-y-4">
              {/* Gênero */}
              <div className="space-y-2">
                <Label htmlFor="gender">Gênero *</Label>
                <Select value={formData.gender} onValueChange={(value) => handleInputChange('gender', value)}>
                  <SelectTrigger>
                    <SelectValue placeholder="Selecione o gênero" />
                  </SelectTrigger>
                  <SelectContent>
                    {GENDER_OPTIONS.map(option => (
                      <SelectItem key={option.value} value={option.value}>
                        {option.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              {/* Idade */}
              <div className="space-y-2">
                <Label htmlFor="age">Idade *</Label>
                <Input
                  id="age"
                  type="number"
                  placeholder="Ex: 65"
                  value={formData.age}
                  onChange={(e) => handleInputChange('age', e.target.value)}
                  required
                />
              </div>

              {/* Hipertensão */}
              <div className="space-y-2">
                <Label htmlFor="hypertension">Hipertensão *</Label>
                <Select value={formData.hypertension} onValueChange={(value) => handleInputChange('hypertension', value)}>
                  <SelectTrigger>
                    <SelectValue placeholder="Possui hipertensão?" />
                  </SelectTrigger>
                  <SelectContent>
                    {BOOLEAN_OPTIONS.map(option => (
                      <SelectItem key={option.value} value={option.value.toString()}>
                        {option.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              {/* Doença Cardíaca */}
              <div className="space-y-2">
                <Label htmlFor="heart_disease">Doença Cardíaca *</Label>
                <Select value={formData.heart_disease} onValueChange={(value) => handleInputChange('heart_disease', value)}>
                  <SelectTrigger>
                    <SelectValue placeholder="Possui doença cardíaca?" />
                  </SelectTrigger>
                  <SelectContent>
                    {BOOLEAN_OPTIONS.map(option => (
                      <SelectItem key={option.value} value={option.value.toString()}>
                        {option.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              {/* Estado Civil */}
              <div className="space-y-2">
                <Label htmlFor="ever_married">Já foi casado(a)? *</Label>
                <Select value={formData.ever_married} onValueChange={(value) => handleInputChange('ever_married', value)}>
                  <SelectTrigger>
                    <SelectValue placeholder="Selecione" />
                  </SelectTrigger>
                  <SelectContent>
                    {EVER_MARRIED_OPTIONS.map(option => (
                      <SelectItem key={option.value} value={option.value}>
                        {option.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              {/* Tipo de Trabalho */}
              <div className="space-y-2">
                <Label htmlFor="work_type">Tipo de Trabalho *</Label>
                <Select value={formData.work_type} onValueChange={(value) => handleInputChange('work_type', value)}>
                  <SelectTrigger>
                    <SelectValue placeholder="Selecione o tipo de trabalho" />
                  </SelectTrigger>
                  <SelectContent>
                    {WORK_TYPE_OPTIONS.map(option => (
                      <SelectItem key={option.value} value={option.value}>
                        {option.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              {/* Tipo de Residência */}
              <div className="space-y-2">
                <Label htmlFor="residence_type">Tipo de Residência *</Label>
                <Select value={formData.residence_type} onValueChange={(value) => handleInputChange('residence_type', value)}>
                  <SelectTrigger>
                    <SelectValue placeholder="Selecione" />
                  </SelectTrigger>
                  <SelectContent>
                    {RESIDENCE_TYPE_OPTIONS.map(option => (
                      <SelectItem key={option.value} value={option.value}>
                        {option.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              {/* Nível de Glicose */}
              <div className="space-y-2">
                <Label htmlFor="avg_glucose_level">Nível Médio de Glicose (mg/dL) *</Label>
                <Input
                  id="avg_glucose_level"
                  type="number"
                  step="0.01"
                  placeholder="Ex: 95.5"
                  value={formData.avg_glucose_level}
                  onChange={(e) => handleInputChange('avg_glucose_level', e.target.value)}
                  required
                />
              </div>

              {/* IMC */}
              <div className="space-y-2">
                <Label htmlFor="bmi">IMC (Índice de Massa Corporal)</Label>
                <Input
                  id="bmi"
                  type="number"
                  step="0.1"
                  placeholder="Ex: 25.3 (opcional)"
                  value={formData.bmi}
                  onChange={(e) => handleInputChange('bmi', e.target.value)}
                />
              </div>

              {/* Status de Fumante */}
              <div className="space-y-2">
                <Label htmlFor="smoking_status">Status de Fumante *</Label>
                <Select value={formData.smoking_status} onValueChange={(value) => handleInputChange('smoking_status', value)}>
                  <SelectTrigger>
                    <SelectValue placeholder="Selecione o status" />
                  </SelectTrigger>
                  <SelectContent>
                    {SMOKING_STATUS_OPTIONS.map(option => (
                      <SelectItem key={option.value} value={option.value}>
                        {option.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              {/* Botões */}
              <div className="flex gap-3 pt-4">
                <Button type="submit" disabled={isLoading} className="flex-1">
                  {isLoading ? (
                    <>
                      <LoadingSpinner size="sm" className="mr-2" />
                      Analisando...
                    </>
                  ) : (
                    'Avaliar Risco'
                  )}
                </Button>
                <Button type="button" variant="outline" onClick={resetForm}>
                  Limpar
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>

        {/* Resultado */}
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
              {/* Resultado Principal */}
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
                  
                  <Progress 
                    value={result.stroke_probability * 100} 
                    className="h-3"
                  />
                </CardContent>
              </Card>

              {/* Fatores de Risco */}
              {result.risk_factors && (
                <Card>
                  <CardHeader>
                    <CardTitle>Análise de Fatores de Risco</CardTitle>
                    <CardDescription>
                      Fatores que contribuem para o resultado da avaliação
                    </CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    {/* Fatores Positivos */}
                    {result.risk_factors.positive_contributors?.length > 0 && (
                      <div>
                        <h4 className="font-medium text-red-700 flex items-center gap-2 mb-2">
                          <TrendingUp className="h-4 w-4" />
                          Fatores que Aumentam o Risco
                        </h4>
                        <div className="space-y-2">
                          {result.risk_factors.positive_contributors.map((factor, index) => (
                            <div key={index} className="flex justify-between items-center p-2 bg-red-50 rounded">
                              <span className="text-sm">{factor.feature}</span>
                              <span className="text-sm font-medium text-red-600">
                                +{factor.impact.toFixed(3)}
                              </span>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Fatores Negativos */}
                    {result.risk_factors.negative_contributors?.length > 0 && (
                      <div>
                        <h4 className="font-medium text-green-700 flex items-center gap-2 mb-2">
                          <TrendingDown className="h-4 w-4" />
                          Fatores que Diminuem o Risco
                        </h4>
                        <div className="space-y-2">
                          {result.risk_factors.negative_contributors.map((factor, index) => (
                            <div key={index} className="flex justify-between items-center p-2 bg-green-50 rounded">
                              <span className="text-sm">{factor.feature}</span>
                              <span className="text-sm font-medium text-green-600">
                                {factor.impact.toFixed(3)}
                              </span>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                  </CardContent>
                </Card>
              )}

              {/* Recomendações */}
              <Card className="border-blue-200 bg-blue-50">
                <CardHeader>
                  <CardTitle className="text-blue-800">Recomendações</CardTitle>
                </CardHeader>
                <CardContent className="text-blue-700">
                  <ul className="space-y-2 text-sm">
                    {result.stroke_risk === 'Alto Risco' ? (
                      <>
                        <li>• Consulte um médico imediatamente para avaliação detalhada</li>
                        <li>• Monitore regularmente a pressão arterial e glicose</li>
                        <li>• Adote um estilo de vida saudável com exercícios regulares</li>
                        <li>• Mantenha uma dieta balanceada e baixa em sódio</li>
                        <li>• Evite o tabagismo e o consumo excessivo de álcool</li>
                      </>
                    ) : (
                      <>
                        <li>• Mantenha os hábitos saudáveis atuais</li>
                        <li>• Realize check-ups médicos regulares</li>
                        <li>• Continue monitorando os fatores de risco</li>
                        <li>• Pratique exercícios físicos regularmente</li>
                        <li>• Mantenha uma alimentação equilibrada</li>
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


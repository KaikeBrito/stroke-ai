import { useState, useRef, useEffect } from 'react';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';  
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { LoadingSpinner } from '../components/ui/LoadingSpinner';
import { StatusBadge } from '../components/ui/StatusBadge';
import { Progress } from '../components/ui/progress';
import { Upload, Image as ImageIcon, AlertTriangle, CheckCircle, X, Eye, User as UserIcon } from 'lucide-react';
import { apiService } from '../services/apiService';

export function ImageDetection() {

  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [isPatientSelected, setIsPatientSelected] = useState(false);

  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isVisualizing, setIsVisualizing] = useState(false);
  const [visualizedImageUrl, setVisualizedImageUrl] = useState(null);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const fileInputRef = useRef(null);

  const [patientInfo, setPatientInfo] = useState({
    full_name: '',
    date_of_birth: '',
    medical_record_number: '',
    cpf: ''
  });

  // Efeito para buscar pacientes
  useEffect(() => {
    if (searchQuery.length < 2) {
      setSearchResults([]);
      return;
    }
    const debounceTimeout = setTimeout(async () => {
      const results = await apiService.searchPatients(searchQuery);
      setSearchResults(results);
    }, 300);
    return () => clearTimeout(debounceTimeout);
  }, [searchQuery]);

  const handleSelectPatient = (patient) => {
      setPatientInfo(patient);
      setIsPatientSelected(true); 
      setSearchResults([]); 
      setSearchQuery(''); 
    };

    const resetPatientSelection = () => {
      setIsPatientSelected(false);
      setPatientInfo({ full_name: '', date_of_birth: '', medical_record_number: '' });
    };


  const clearImageSelection = () => {
    setSelectedFile(null);
    setPreviewUrl(null);
    setResult(null);
    setError(null);
    setVisualizedImageUrl(null);
    // Limpa o valor do input de arquivo para permitir o re-upload do mesmo arquivo
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  const handleFileSelect = (file) => {
    if (file && file.type.startsWith('image/')) {
      setSelectedFile(file);
      setPreviewUrl(URL.createObjectURL(file));
      setResult(null);
      setError(null);
      setVisualizedImageUrl(null);
    } else {
      setError('Por favor, selecione um arquivo de imagem válido.');
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    const file = e.dataTransfer.files[0];
    handleFileSelect(file);
  };

  const handleDragOver = (e) => {
    e.preventDefault();
  };

  const handleFileInputChange = (e) => {
    const file = e.target.files[0];
    handleFileSelect(file);
  };

  const handleAnalyze = async () => {
    if (!selectedFile || !patientInfo.full_name || !patientInfo.date_of_birth || !patientInfo.medical_record_number) {
      setError('Por favor, preencha todos os dados do paciente e selecione uma imagem.');
      return;
    }

    setIsLoading(true);
    setError(null);
    setResult(null);
    setVisualizedImageUrl(null);

    try {
      const analysisResult = await apiService.detectStrokeFromImage(patientInfo, selectedFile);
      setResult(analysisResult);
      console.log("Análise de imagem salva com sucesso no banco de dados!");
    } catch (err) {
      setError(err.message);
    } finally {
      setIsLoading(false);
    }
  };

  const handleVisualize = async () => {
    if (!selectedFile) return;

    setIsVisualizing(true);
    setError(null);
    try {
      const imageBlob = await apiService.visualizeDetection(selectedFile);
      const imageUrl = URL.createObjectURL(imageBlob);
      setVisualizedImageUrl(imageUrl);
    } catch (err) {
      setError(`Erro ao gerar visualização: ${err.message}`);
    } finally {
      setIsVisualizing(false);
    }
  };

  const resetForm = () => {
    setPatientInfo({ full_name: '', date_of_birth: '', medical_record_number: '', cpf: '' });
    setIsPatientSelected(false);
    clearImageSelection(); // Reutiliza a função de limpar imagem
  };

  const getConfidenceColor = (confidence) => {
    if (confidence >= 0.8) return 'text-green-600';
    if (confidence >= 0.6) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getStrokeStatusBadge = (hasStroke, isDarkMode) => {
    if (hasStroke) {
      return isDarkMode
        ? {
            variant: "error",
            textClass: "text-red-300",
            bgClass: "bg-red-900/30",
          }
        : {
            variant: "error",
            textClass: "text-red-700",
            bgClass: "bg-red-100",
          };
    }

    return isDarkMode
      ? {
          variant: "success",
          textClass: "text-green-300",
          bgClass: "bg-green-900/30",
        }
      : {
          variant: "success",
          textClass: "text-green-700",
          bgClass: "bg-green-100",
        };
  };



  return (
    <div className="space-y-8">
      {/* Cabeçalho */}
      <div>
        <h1 className="text-3xl font-bold text-foreground">Detecção de AVC por Imagem</h1>
        <p className="text-muted-foreground mt-2">
          Identifique o paciente e faça upload de uma tomografia para análise.
        </p>
      </div>
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 items-start">
        {/* Card unificado para dados e upload */}
        <Card>
          <CardHeader>
            <CardTitle>1. Dados da Análise</CardTitle>
            <CardDescription>
              Primeiro, identifique o paciente. Depois, faça o upload da imagem.
            </CardDescription>
          </CardHeader>
          
          <CardContent className="space-y-6">
            {/* ======================= NOVA SEÇÃO DE IDENTIFICAÇÃO DO PACIENTE ======================= */}
            <div className="space-y-4 p-4 border rounded-lg bg-gray-50 dark:bg-gray-800 relative">
              <div className="flex flex-wrap justify-between items-center">
                <h3 className="font-semibold text-lg flex items-center gap-2">
                  <UserIcon className="h-5 w-5"/>
                  Identificação do Paciente
                </h3>
                {isPatientSelected && (
                  <Button variant="outline" size="sm" onClick={resetPatientSelection}>
                    <X className="h-4 w-4 mr-2" />
                    Trocar Paciente
                  </Button>
                )}
              </div>

              {!isPatientSelected ? (
                // --- MODO DE BUSCA ---
                <div className="space-y-2">
                  <Label htmlFor="search_patient">Buscar Paciente *</Label>
                  <Input 
                    id="search_patient" 
                    placeholder="Digite o nome ou nº do prontuário..."
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                  />
                  {searchResults.length > 0 && (
                    <div className="absolute z-10 w-full bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-md mt-1 shadow-lg max-h-60 overflow-y-auto">
                      <ul className="divide-y divide-gray-100 dark:divide-gray-800">
                        {searchResults.map((patient) => (
                          <li 
                            key={patient.medical_record_number} 
                            className="p-3 hover:bg-gray-100 dark:hover:bg-gray-800 cursor-pointer"
                            onClick={() => handleSelectPatient(patient)}
                          >
                            <p className="font-semibold">{patient.full_name}</p>
                            <p className="text-sm text-muted-foreground">MRN: {patient.medical_record_number}</p>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              ) : (
                // --- MODO DE VISUALIZAÇÃO DO PACIENTE SELECIONADO ---
                <div className="space-y-3 pt-2">
                  <div className="space-y-1">
                    <Label htmlFor="full_name">Nome Completo</Label>
                    <Input id="full_name" value={patientInfo.full_name} disabled />
                  </div>
                  <div className="space-y-1">
                    <Label htmlFor="date_of_birth">Data de Nascimento</Label>
                    <Input id="date_of_birth" type="date" value={patientInfo.date_of_birth} disabled />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="cpf">CPF *</Label>
                    <Input id="cpf" placeholder="000.000.000-00" value={patientInfo.cpf} disabled />
                  </div>
                  <div className="space-y-1">
                    <Label htmlFor="medical_record_number">Nº do Prontuário (MRN)</Label>
                    <Input id="medical_record_number" value={patientInfo.medical_record_number} disabled />
                  </div>
                </div>
              )}
            </div>
            {/* ======================= FIM DA NOVA SEÇÃO ======================= */}

            {/* Seção de Upload de Imagem (inalterada) */}
            <div
              className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center hover:border-primary transition-colors cursor-pointer"
              onDrop={handleDrop}
              onDragOver={handleDragOver}
              onClick={() => fileInputRef.current?.click()}
            >
              <input
                ref={fileInputRef}
                type="file"
                accept="image/*"
                onChange={handleFileInputChange}
                className="hidden"
              />

              {previewUrl ? (
                <div className="space-y-4">
                  <img
                    src={previewUrl}
                    alt="Preview"
                    className="max-w-full max-h-64 mx-auto rounded-lg shadow-md"
                  />
                  <div className="flex items-center justify-center gap-2">
                    <ImageIcon className="h-5 w-5 text-green-600" />
                    <span className="text-sm text-green-600 font-medium">
                      {selectedFile?.name}
                    </span>
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={(e) => {
                        e.stopPropagation();
                        clearImageSelection();
                      }}
                    >
                      <X className="h-4 w-4" />
                    </Button>
                  </div>
                </div>
              ) : (
                <div className="space-y-4">
                  <Upload className="h-12 w-12 text-gray-400 mx-auto" />
                  <div>
                    <p className="text-lg font-medium">Clique ou arraste uma imagem aqui</p>
                    <p className="text-sm text-muted-foreground">
                      Formatos suportados: JPEG, PNG, etc.
                    </p>
                  </div>
                </div>
              )}
            </div>

            {/* Botões de Ação (inalterados) */}
            <div className="flex gap-3">
              <Button
                onClick={handleAnalyze}
                disabled={!selectedFile || !isPatientSelected || isLoading}
                className="flex-1"
              >
                {isLoading ? (
                  <>
                    <LoadingSpinner size="sm" className="mr-2" />
                    Analisando...
                  </>
                ) : (
                  'Analisar Imagem'
                )}
              </Button>
              <Button variant="outline" onClick={resetForm}>
                Limpar
              </Button>
            </div>
            
          </CardContent>
        </Card>

        {/* Coluna de Resultados (permanece igual) */}
        <div className="space-y-6">
          {error && (
            <Card className="border-red-200 bg-red-50">
              <CardHeader>
                <CardTitle className="text-red-800 flex items-center gap-2">
                  <AlertTriangle className="h-5 w-5" />
                  Erro na Análise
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
                    {result.has_stroke ? (
                      <AlertTriangle className="h-5 w-5 text-red-500" />
                    ) : (
                      <CheckCircle className="h-5 w-5 text-green-500" />
                    )}
                    Resultado da Análise
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="text-center space-y-3">
                    <StatusBadge status={getStrokeStatusBadge(result.has_stroke)}>
                      {result.has_stroke ? 'AVC Detectado' : 'Normal'}
                    </StatusBadge>

                    <div>
                      <div className={`text-2xl font-bold ${getConfidenceColor(result.confidence)}`}>
                        {(result.confidence * 100).toFixed(1)}%
                      </div>
                      <p className="text-muted-foreground text-sm">Confiança da Predição</p>
                    </div>

                    <Progress
                      value={result.confidence * 100}
                      className="h-3"
                    />
                  </div>

                  {result.has_stroke && (
                    <div className="text-center p-3 bg-red-50 rounded-lg">
                      <p className="text-sm font-medium text-red-800">
                        Tipo de AVC Detectado: {result.stroke_type}
                      </p>
                    </div>
                  )}

                  <div className="pt-2">
                    <Button
                      onClick={handleVisualize}
                      disabled={isVisualizing}
                      className="w-full"
                    >
                      {isVisualizing ? (
                        <>
                          <LoadingSpinner size="sm" className="mr-2" />
                          Gerando Visualização...
                        </>
                      ) : (
                        <>
                          <Eye className="mr-2 h-4 w-4" />
                          Visualizar Análise (Grad-CAM)
                        </>
                      )}
                    </Button>
                  </div>
                </CardContent>
              </Card>

              {/* Análise Visual (Grad-CAM) */}
              {visualizedImageUrl && (
                <Card>
                  <CardHeader>
                    <CardTitle>Análise Visual (Grad-CAM)</CardTitle>
                    <CardDescription>
                      O mapa de calor (heatmap) destaca as regiões que o modelo considerou mais importantes para a predição.
                    </CardDescription>
                  </CardHeader>
                  <CardContent className="flex justify-center items-center">
                    <img
                      src={visualizedImageUrl}
                      alt="Análise Visual Grad-CAM"
                      className="rounded-lg shadow-md max-w-full"
                    />
                  </CardContent>
                </Card>
              )}

              {/* Detalhes das Probabilidades */}
              <Card>
                <CardHeader>
                  <CardTitle>Análise Detalhada</CardTitle>
                  <CardDescription>
                    Probabilidades para todas as classes analisadas
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    {Object.entries(result.all_probabilities || {}).map(([className, probability]) => (
                      <div key={className} className="space-y-1">
                        <div className="flex justify-between items-center">
                          <span className="text-sm font-medium">{className}</span>
                          <span className="text-sm text-muted-foreground">
                            {(probability * 100).toFixed(1)}%
                          </span>
                        </div>
                        <Progress value={probability * 100} className="h-2" />
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>

              {/* Recomendações */}
              <Card className={result.has_stroke ? "border-red-200 bg-red-50" : "border-green-200 bg-green-50"}>
                <CardHeader>
                  <CardTitle className={result.has_stroke ? "text-red-800" : "text-green-800"}>
                    Recomendações
                  </CardTitle>
                </CardHeader>
                <CardContent className={result.has_stroke ? "text-red-700" : "text-green-700"}>
                  <ul className="space-y-2 text-sm">
                    {result.has_stroke ? (
                      <>
                        <li>• <strong>URGENTE:</strong> Procure atendimento médico imediato</li>
                        <li>• Confirme o diagnóstico com um neurologista</li>
                        <li>• Realize exames complementares conforme orientação médica</li>
                      </>
                    ) : (
                      <>
                        <li>• Resultado sugere ausência de AVC na imagem analisada</li>
                        <li>• Continue o acompanhamento médico regular</li>
                        <li>• Considere outros exames se houver suspeita clínica</li>
                      </>
                    )}
                  </ul>
                </CardContent>
              </Card>
            </>
          )}

          {/* Card de Informações Iniciais */}
          {!result && !error && (
            <Card className="border-yellow-200 bg-yellow-50">
              <CardHeader>
                <CardTitle className="text-yellow-800 flex items-center gap-2">
                  <AlertTriangle className="h-5 w-5" />
                  Informações Importantes
                </CardTitle>
              </CardHeader>
              <CardContent className="text-yellow-700">
                <ul className="space-y-2 text-sm">
                  <li>• Esta ferramenta é um auxílio ao diagnóstico médico</li>
                  <li>• O resultado deve sempre ser validado por um profissional</li>
                </ul>
              </CardContent>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
}
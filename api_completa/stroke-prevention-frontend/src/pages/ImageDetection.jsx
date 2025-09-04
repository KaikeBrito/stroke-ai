import { useState, useRef } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { LoadingSpinner } from '../components/ui/LoadingSpinner';
import { StatusBadge } from '../components/ui/StatusBadge';
import { Progress } from '../components/ui/progress';
import { Upload, Image as ImageIcon, AlertTriangle, CheckCircle, X, Eye } from 'lucide-react';
import { apiService } from '../services/api';

export function ImageDetection() {
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isVisualizing, setIsVisualizing] = useState(false);
  const [visualizedImageUrl, setVisualizedImageUrl] = useState(null);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const fileInputRef = useRef(null);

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
    if (!selectedFile) {
      setError('Por favor, selecione uma imagem primeiro.');
      return;
    }

    setIsLoading(true);
    setError(null);
    setResult(null);
    setVisualizedImageUrl(null);

    try {
      const response = await apiService.detectStrokeFromImage(selectedFile);
      setResult(response);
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

  const resetAnalysis = () => {
    setSelectedFile(null);
    setPreviewUrl(null);
    setResult(null);
    setError(null);
    setVisualizedImageUrl(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  const getConfidenceColor = (confidence) => {
    if (confidence >= 0.8) return 'text-green-600';
    if (confidence >= 0.6) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getStrokeStatusBadge = (hasStroke) => {
    return hasStroke ? 'error' : 'success';
  };

  return (
    <div className="space-y-8">
      {/* Cabeçalho */}
      <div>
        <h1 className="text-3xl font-bold text-foreground">Detecção de AVC por Imagem</h1>
        <p className="text-muted-foreground mt-2">
          Faça upload de uma imagem de tomografia cerebral para análise automática
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Upload de Imagem */}
        <Card>
          <CardHeader>
            <CardTitle>Upload de Imagem</CardTitle>
            <CardDescription>
              Selecione uma imagem de tomografia cerebral (JPEG, PNG, etc.)
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {/* Área de Drop */}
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
                        resetAnalysis();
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
                      Formatos suportados: JPEG, PNG, GIF
                    </p>
                  </div>
                </div>
              )}
            </div>

            {/* Botões de Ação */}
            <div className="flex gap-3">
              <Button
                onClick={handleAnalyze}
                disabled={!selectedFile || isLoading}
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
              <Button variant="outline" onClick={resetAnalysis}>
                Limpar
              </Button>
            </div>

            {/* Informações sobre a análise */}
            <Card className="border-blue-200 bg-blue-50">
              <CardContent className="pt-4">
                <div className="text-sm text-blue-700 space-y-1">
                  <p className="font-medium">Sobre a análise:</p>
                  <ul className="space-y-1 text-xs">
                    <li>• O modelo detecta sinais de AVC em tomografias cerebrais</li>
                    <li>• Identifica hemorragias e isquemias</li>
                    <li>• Fornece confiança da predição</li>
                    <li>• Resultado deve ser validado por profissional médico</li>
                  </ul>
                </div>
              </CardContent>
            </Card>
          </CardContent>
        </Card>

        {/* Coluna de Resultados */}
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
                        <li>• Monitore sinais vitais do paciente</li>
                        <li>• Documente o horário de início dos sintomas</li>
                      </>
                    ) : (
                      <>
                        <li>• Resultado sugere ausência de AVC na imagem analisada</li>
                        <li>• Continue o acompanhamento médico regular</li>
                        <li>• Monitore sintomas clínicos do paciente</li>
                        <li>• Considere outros exames se houver suspeita clínica</li>
                        <li>• Mantenha prevenção de fatores de risco</li>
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
                  <li>• Em caso de emergência, procure atendimento imediato</li>
                  <li>• A qualidade da imagem afeta a precisão da análise</li>
                  <li>• Use apenas imagens de tomografia cerebral</li>
                </ul>
              </CardContent>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
}
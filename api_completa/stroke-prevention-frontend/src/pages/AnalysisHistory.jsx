// src/pages/AnalysisHistory.jsx
import { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../components/ui/card';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../components/ui/table';
import { Input } from '../components/ui/input';
import { Button } from '../components/ui/button';
import { LoadingSpinner } from '../components/ui/LoadingSpinner';
import { StatusBadge } from '../components/ui/StatusBadge';
import { AlertTriangle, Search, ArrowLeft, FileDown } from 'lucide-react';
import { Tabs, TabsContent, TabsList, TabsTrigger } from "../components/ui/tabs";
import { apiService } from '../services/apiService';

export function AnalysisHistory() {
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [selectedPatient, setSelectedPatient] = useState(null);
  const [isDownloading, setIsDownloading] = useState(false);

  const [imageHistory, setImageHistory] = useState([]);
  const [clinicalHistory, setClinicalHistory] = useState([]);
  
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (searchQuery.length < 2) {
      setSearchResults([]);
      return;
    }
    const debounceTimeout = setTimeout(async () => {
      setIsLoading(true);
      try {
        const results = await apiService.searchPatients(searchQuery);
        setSearchResults(results);
      } catch (err) {
        setError(err.message);
      } finally {
        setIsLoading(false);
      }
    }, 500);

    return () => clearTimeout(debounceTimeout);
  }, [searchQuery]);

  const handleSelectPatient = async (patient) => {
    setSelectedPatient(patient);
    setIsLoading(true);
    setError(null);
    try {
      const [imageData, clinicalData] = await Promise.all([
        apiService.getHistoryForPatient(patient.id),
        apiService.getClinicalHistoryForPatient(patient.id)
      ]);
      setImageHistory(imageData);
      setClinicalHistory(clinicalData);
    } catch (err) {
      setError(err.message);
    } finally {
      setIsLoading(false);
    }
  };
  
  const handleGenerateReport = async () => {
    if (!selectedPatient) return;
    setIsDownloading(true);
    setError(null);
    try {
      await apiService.downloadPatientReport(selectedPatient.id);
    } catch (err) {
      setError("Falha ao gerar o relatório: " + err.message);
    } finally {
      setIsDownloading(false);
    }
  };

  const handleGoBack = () => {
    setSelectedPatient(null);
    setImageHistory([]);
    setClinicalHistory([]);
    setSearchQuery('');
    setSearchResults([]);
    setError(null);
  };

  // Se um paciente foi selecionado, mostra o relatório completo com abas
  // Se um paciente foi selecionado, mostra o relatório completo com abas
  if (selectedPatient) {
    return (
      <div className="space-y-8 animate-in fade-in-50">
        {/* RESPONSIVIDADE: Botões que quebram a linha em telas pequenas */}
        <div className="flex flex-wrap items-center gap-2">
            <Button variant="outline" onClick={handleGoBack}>
                <ArrowLeft className="h-4 w-4 mr-2" />
                <span className="hidden sm:inline">Voltar para a busca</span>
                <span className="sm:hidden">Voltar</span>
            </Button>
            <Button onClick={handleGenerateReport} disabled={isDownloading}>
                {isDownloading ? (
                    <><LoadingSpinner size="sm" className="mr-2" /> Gerando...</>
                ) : (
                    <><FileDown className="h-4 w-4 mr-2" /> 
                    <span className="hidden sm:inline">Gerar Relatório PDF</span>
                    <span className="sm:hidden">Gerar PDF</span>
                    </>
                )}
            </Button>
        </div>
        
        <div>
          {/* RESPONSIVIDADE: Tamanho da fonte ajustado para telas menores */}
          <h1 className="text-2xl sm:text-3xl font-bold">Histórico Completo do Paciente</h1>
          <p className="text-xl sm:text-2xl text-muted-foreground">{selectedPatient.full_name}</p>
          <p className="text-sm text-muted-foreground">MRN: {selectedPatient.medical_record_number}</p>
        </div>

        {isLoading ? <LoadingSpinner /> : (
          <Tabs defaultValue="image_analysis">
            {/* RESPONSIVIDADE: Abas ficam com largura automática em telas menores */}
            <TabsList className="grid w-full sm:w-[400px] grid-cols-2">
              <TabsTrigger value="image_analysis">Análises de Imagem</TabsTrigger>
              <TabsTrigger value="risk_assessment">Avaliações de Risco</TabsTrigger>
            </TabsList>

            {/* ABA DE ANÁLISES DE IMAGEM */}
            <TabsContent value="image_analysis">
              <Card>
                <CardHeader><CardTitle>Resultados de Imagem</CardTitle></CardHeader>
                <CardContent>
                  {/* RESPONSIVIDADE: Oculta a tabela em mobile e mostra uma lista de cartões */}
                  <div className="hidden md:block">
                    <Table>
                      <TableHeader>
                        <TableRow>
                          <TableHead>Data</TableHead>
                          <TableHead>Diagnóstico</TableHead>
                          <TableHead className="text-right">Confiança</TableHead>
                        </TableRow>
                      </TableHeader>
                      <TableBody>
                        {imageHistory.length > 0 ? imageHistory.map(analysis => (
                          <TableRow key={analysis.id}>
                            <TableCell>{new Date(analysis.created_at).toLocaleString('pt-BR', { dateStyle: 'short', timeStyle: 'short' })}</TableCell>
                            <TableCell>
                              <StatusBadge status={analysis.has_stroke ? 'error' : 'success'}>
                                {analysis.predicted_class}
                              </StatusBadge>
                            </TableCell>
                            <TableCell className="text-right font-mono">{(analysis.confidence * 100).toFixed(1)}%</TableCell>
                          </TableRow>
                        )) : <TableRow><TableCell colSpan="3" className="text-center h-24">Nenhum registro de imagem encontrado.</TableCell></TableRow>}
                      </TableBody>
                    </Table>
                  </div>
                  {/* RESPONSIVIDADE: Lista de cartões visível apenas em mobile */}
                  <div className="md:hidden space-y-4">
                    {imageHistory.length > 0 ? imageHistory.map(analysis => (
                        <Card key={analysis.id} className="p-4">
                            <div className="flex justify-between items-center mb-2">
                                <StatusBadge status={analysis.has_stroke ? 'error' : 'success'}>{analysis.predicted_class}</StatusBadge>
                                <p className="text-sm font-mono font-semibold">{(analysis.confidence * 100).toFixed(1)}%</p>
                            </div>
                            <p className="text-xs text-muted-foreground">
                                {new Date(analysis.created_at).toLocaleString('pt-BR', { dateStyle: 'long', timeStyle: 'short' })}
                            </p>
                        </Card>
                    )) : <p className="text-center text-sm text-muted-foreground py-10">Nenhum registro de imagem encontrado.</p>}
                  </div>
                </CardContent>
              </Card>
            </TabsContent>

            {/* ABA DE AVALIAÇÕES DE RISCO CLÍNICO */}
            <TabsContent value="risk_assessment">
              <Card>
                <CardHeader><CardTitle>Resultados de Avaliação de Risco</CardTitle></CardHeader>
                <CardContent>
                   {/* RESPONSIVIDADE: Oculta a tabela em mobile */}
                  <div className="hidden md:block">
                    <Table>
                      <TableHeader>
                        <TableRow>
                          <TableHead>Data</TableHead>
                          <TableHead>Risco Previsto</TableHead>
                          <TableHead>Gênero</TableHead>
                          <TableHead>Idade</TableHead>
                          <TableHead className="text-right">Probabilidade</TableHead>
                        </TableRow>
                      </TableHeader>
                      <TableBody>
                        {clinicalHistory.length > 0 ? clinicalHistory.map(pred => (
                          <TableRow key={pred.id}>
                           <TableCell>{new Date(pred.created_at).toLocaleString('pt-BR', { dateStyle: 'short', timeStyle: 'short' })}</TableCell>
                           <TableCell>
                               <StatusBadge status={pred.stroke_risk === 'Alto Risco' ? 'error' : 'success'}>
                                   {pred.stroke_risk}
                               </StatusBadge>
                           </TableCell>
                           <TableCell>{pred.gender || 'N/A'}</TableCell>
                           <TableCell>{pred.age || 'N/A'}</TableCell>
                           <TableCell className="text-right font-mono">
                               {typeof pred.stroke_probability === 'number' ? `${(pred.stroke_probability * 100).toFixed(1)}%` : 'N/A'}
                           </TableCell>
                          </TableRow>
                        )) : <TableRow><TableCell colSpan="5" className="text-center h-24">Nenhum registro de avaliação de risco encontrado.</TableCell></TableRow>}
                      </TableBody>
                    </Table>
                  </div>
                  {/* RESPONSIVIDADE: Lista de cartões visível em mobile */}
                  <div className="md:hidden space-y-4">
                     {clinicalHistory.length > 0 ? clinicalHistory.map(pred => (
                         <Card key={pred.id} className="p-4">
                             <div className="flex justify-between items-start mb-2 gap-2">
                                <StatusBadge status={pred.stroke_risk === 'Alto Risco' ? 'error' : 'success'}>{pred.stroke_risk}</StatusBadge>
                                <p className="text-sm font-mono font-semibold text-right">
                                    {typeof pred.stroke_probability === 'number' ? `${(pred.stroke_probability * 100).toFixed(1)}%` : 'N/A'}
                                </p>
                             </div>
                             <div className="text-xs text-muted-foreground space-y-1">
                                <p><strong>Data:</strong> {new Date(pred.created_at).toLocaleString('pt-BR', { dateStyle: 'short', timeStyle: 'short' })}</p>
                                <p><strong>Gênero:</strong> {pred.gender || 'N/A'} | <strong>Idade:</strong> {pred.age || 'N/A'}</p>
                             </div>
                         </Card>
                     )) : <p className="text-center text-sm text-muted-foreground py-10">Nenhum registro de avaliação de risco encontrado.</p>}
                  </div>
                </CardContent>
              </Card>
            </TabsContent>
          </Tabs>
        )}
      </div>
    );
  }

  // A interface de busca já é bastante responsiva, não precisa de grandes alterações.
  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl sm:text-3xl font-bold">Consultar Histórico do Paciente</h1>
        <p className="text-muted-foreground mt-2">
          Busque por nome, CPF ou prontuário para ver o histórico e gerar relatórios.
        </p>
      </div>
      <Card>
        <CardHeader>
          <CardTitle>Buscar Paciente</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-muted-foreground" />
            <Input 
              placeholder="Digite o nome, CPF ou MRN do paciente..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-10"
            />
          </div>
          {isLoading && <div className="flex justify-center mt-4"><LoadingSpinner /></div>}
          {error && <p className="text-red-500 mt-2">{error}</p>}
          <div className="space-y-2 mt-4">
            {searchResults.map((patient) => (
              <Card key={patient.id} className="hover:bg-accent transition-colors">
                <CardHeader className="cursor-pointer p-4" onClick={() => handleSelectPatient(patient)}>
                  <CardTitle className="text-base">{patient.full_name}</CardTitle>
                  <CardDescription>MRN: {patient.medical_record_number}</CardDescription>
                </CardHeader>
              </Card>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
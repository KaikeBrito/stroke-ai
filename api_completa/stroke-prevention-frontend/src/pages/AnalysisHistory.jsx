// src/pages/AnalysisHistory.jsx (ou PatientReport.jsx)

import { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../components/ui/card';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../components/ui/table';
import { Input } from '../components/ui/input';
import { Button } from '../components/ui/button';
import { LoadingSpinner } from '../components/ui/LoadingSpinner';
import { StatusBadge } from '../components/ui/StatusBadge';
import { AlertTriangle, Search, ArrowLeft } from 'lucide-react';
// << 1. IMPORTAR COMPONENTES DE ABAS >>
import { Tabs, TabsContent, TabsList, TabsTrigger } from "../components/ui/tabs";
import { apiService } from '../services/apiService';

export function AnalysisHistory() {
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [selectedPatient, setSelectedPatient] = useState(null);
  
  // << 2. ESTADOS SEPARADOS PARA CADA TIPO DE HISTÓRICO >>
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
      // << 3. BUSCAR OS DOIS HISTÓRICOS EM PARALELO >>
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
  
  const handleGoBack = () => {
    setSelectedPatient(null);
    setImageHistory([]);
    setClinicalHistory([]);
    setSearchQuery('');
    setSearchResults([]);
    setError(null);
  };

  // Se um paciente foi selecionado, mostra o relatório completo com abas
  if (selectedPatient) {
    return (
      <div className="space-y-8">
        <Button variant="outline" onClick={handleGoBack} className="flex items-center gap-2">
          <ArrowLeft className="h-4 w-4" /> Voltar para a busca
        </Button>
        
        <div>
          <h1 className="text-3xl font-bold">Histórico Completo do Paciente</h1>
          <p className="text-2xl text-muted-foreground">{selectedPatient.full_name}</p>
          <p className="text-sm text-muted-foreground">MRN: {selectedPatient.medical_record_number}</p>
        </div>

        {isLoading ? <LoadingSpinner /> : (
          <Tabs defaultValue="image_analysis">
            <TabsList className="grid w-full grid-cols-2">
              <TabsTrigger value="image_analysis">Análises de Imagem</TabsTrigger>
              <TabsTrigger value="risk_assessment">Avaliações de Risco Clínico</TabsTrigger>
            </TabsList>

            {/* ABA DE ANÁLISES DE IMAGEM */}
            <TabsContent value="image_analysis">
              <Card>
                <CardHeader><CardTitle>Resultados de Imagem</CardTitle></CardHeader>
                <CardContent>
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
                </CardContent>
              </Card>
            </TabsContent>

            {/* ABA DE AVALIAÇÕES DE RISCO CLÍNICO */}
            <TabsContent value="risk_assessment">
              <Card>
                <CardHeader><CardTitle>Resultados de Avaliação de Risco</CardTitle></CardHeader>
                <CardContent>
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
                            {typeof pred.stroke_probability === 'number' 
                            ? `${(pred.stroke_probability * 100).toFixed(1)}%`
                            : 'N/A'}
                        </TableCell>
                        </TableRow>
                      )) : <TableRow><TableCell colSpan="5" className="text-center h-24">Nenhum registro de avaliação de risco encontrado.</TableCell></TableRow>}
                    </TableBody>
                  </Table>
                </CardContent>
              </Card>
            </TabsContent>
          </Tabs>
        )}
      </div>
    );
  }

  // Se nenhum paciente foi selecionado, mostra a interface de busca (código inalterado)
  return (
     <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold">Consultar Histórico do Paciente</h1>
        <p className="text-muted-foreground mt-2">
          Busque por nome ou número de prontuário para ver o histórico completo.
        </p>
      </div>
      <div className="space-y-4">
        <div className="relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-muted-foreground" />
          <Input 
            placeholder="Digite o nome ou MRN do paciente..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="pl-10"
          />
        </div>
        {isLoading && <LoadingSpinner />}
        {error && <p className="text-red-500">{error}</p>}
        <div className="space-y-2">
          {searchResults.map((patient) => (
            <Card key={patient.id} className="hover:bg-accent transition-colors">
              <CardHeader className="cursor-pointer" onClick={() => handleSelectPatient(patient)}>
                <CardTitle className="text-lg">{patient.full_name}</CardTitle>
                <CardDescription>MRN: {patient.medical_record_number}</CardDescription>
              </CardHeader>
            </Card>
          ))}
        </div>
      </div>
    </div>
  );
}
// src/pages/Dashboard.jsx (VERSÃO FINAL E CORRIGIDA)

import { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { FileText, Image, TrendingUp, AlertTriangle, CheckCircle, ServerCrash } from 'lucide-react';
import { StatusBadge } from '../components/ui/StatusBadge';
import { apiService } from '../services/apiService';

// --- Componentes Auxiliares (sem alterações) ---
const StatsSkeleton = () => (
  Array.from({ length: 4 }).map((_, index) => (
    <Card key={index}>
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <div className="h-4 bg-gray-200 rounded w-3/4 animate-pulse"></div>
        <div className="h-4 w-4 bg-gray-200 rounded-full animate-pulse"></div>
      </CardHeader>
      <CardContent>
        <div className="h-8 bg-gray-300 rounded w-1/2 mb-2 animate-pulse"></div>
        <div className="h-3 bg-gray-200 rounded w-full animate-pulse"></div>
      </CardContent>
    </Card>
  ))
);

const ErrorDisplay = ({ message }) => (
  <Card className="border-red-200 bg-red-50 text-red-700 col-span-1 md:col-span-2 lg:col-span-4">
    <CardHeader className="flex flex-row items-center gap-3">
      <ServerCrash className="h-6 w-6 text-red-600" />
      <CardTitle className="text-red-800">Falha ao Carregar Dados</CardTitle>
    </CardHeader>
    <CardContent>
      <p>Não foi possível buscar as estatísticas do dashboard.</p>
      <p className="text-sm mt-1"><strong>Erro:</strong> {message}</p>
    </CardContent>
  </Card>
);


// --- Componente Principal do Dashboard ---
export function Dashboard() {
  const [stats, setStats] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchDashboardData = async () => {
      try {
        const data = await apiService.getDashboardStats();
        console.log('Dados brutos recebidos da API:', data);

        // Validação que agora usa os nomes corretos
        if (!data || !data.assessments_performed) {
          throw new Error("A resposta da API não contém os dados esperados.");
        }

        // ======================= INÍCIO DA CORREÇÃO =======================
        // A formatação agora usa os nomes EXATOS que o seu back-end envia.
        const formattedStats = [
          {
            title: 'Avaliações Realizadas',
            value: data.assessments_performed.value.toLocaleString('pt-BR'),
            // CORRIGIDO: usa 'assessments_performed' e 'change_percent'
            // Também removi a multiplicação por 100, pois seu back-end já retorna o percentual.
            change: `${data.assessments_performed.change_percent > 0 ? '+' : ''}${data.assessments_performed.change_percent.toFixed(0)}%`,
            icon: FileText,
            trend: data.assessments_performed.change_percent >= 0 ? 'up' : 'down',
          },
          {
            title: 'Imagens Analisadas',
            value: data.images_analyzed.value.toLocaleString('pt-BR'),
            // CORRIGIDO: usa 'change_percent'
            change: `${data.images_analyzed.change_percent > 0 ? '+' : ''}${data.images_analyzed.change_percent.toFixed(0)}%`,
            icon: Image,
            trend: data.images_analyzed.change_percent >= 0 ? 'up' : 'down',
          },
          {
            title: 'Alto Risco Detectado',
            value: data.high_risk_detected.value.toLocaleString('pt-BR'),
            // CORRIGIDO: usa 'change_percent'
            change: `${data.high_risk_detected.change_percent > 0 ? '+' : ''}${data.high_risk_detected.change_percent.toFixed(0)}%`,
            icon: AlertTriangle,
            trend: data.high_risk_detected.change_percent >= 0 ? 'up' : 'down',
          },
          {
            title: 'Casos Normais',
            value: data.normal_cases.value.toLocaleString('pt-BR'),
            // CORRIGIDO: usa 'change_percent'
            change: `${data.normal_cases.change_percent > 0 ? '+' : ''}${data.normal_cases.change_percent.toFixed(0)}%`,
            icon: CheckCircle,
            trend: data.normal_cases.change_percent >= 0 ? 'up' : 'down',
          },
        ];
        // ======================= FIM DA CORREÇÃO =======================

        setStats(formattedStats);
      } catch (err) {
        console.error("Erro pego no CATCH do Dashboard:", err);
        setError(err.message);
      } finally {
        setIsLoading(false);
      }
    };

    fetchDashboardData();
  }, []);

  const quickActions = [
    {
      title: 'Nova Avaliação de Risco',
      description: 'Avaliar risco de AVC baseado em dados clínicos',
      icon: FileText,
      href: '/risk-assessment',
      color: 'bg-blue-600'
    },
    {
      title: 'Análise de Imagem',
      description: 'Detectar AVC através de tomografia cerebral',
      icon: Image,
      href: '/image-detection',
      color: 'bg-green-600'
    }
  ];

  return (
    <div className="space-y-8">
      {/* Cabeçalho */}
      <div>
        <h1 className="text-3xl font-bold text-foreground">Dashboard</h1>
        <p className="text-muted-foreground mt-2">
          Visão geral do sistema de prevenção e detecção de AVC
        </p>
      </div>

      {/* Status da API */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <div className="h-3 w-3 bg-green-500 rounded-full animate-pulse"></div>
            Status do Sistema
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex flex-wrap gap-2">
            <StatusBadge status="success">API Online</StatusBadge>
            <StatusBadge status="success">Modelo de Predição Carregado</StatusBadge>
            <StatusBadge status="success">Modelo de Imagem Carregado</StatusBadge>
            <StatusBadge status="info">Última Atualização: Hoje</StatusBadge>
          </div>
        </CardContent>
      </Card>

      {/* Estatísticas */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {isLoading ? (
          <StatsSkeleton />
        ) : error ? (
          <ErrorDisplay message={error} />
        ) : (
          stats.map((stat, index) => {
            const Icon = stat.icon;
            return (
              <Card key={index}>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium text-muted-foreground">
                    {stat.title}
                  </CardTitle>
                  <Icon className="h-4 w-4 text-muted-foreground" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">{stat.value}</div>
                  <p className={`text-xs ${stat.trend === 'up' ? 'text-green-600' : 'text-red-600'} flex items-center gap-1`}>
                    <TrendingUp className={`h-3 w-3 ${stat.trend === 'down' ? 'rotate-180' : ''}`} />
                    {stat.change} em relação ao mês anterior
                  </p>
                </CardContent>
              </Card>
            );
          })
        )}
      </div>

      {/* Ações Rápidas */}
      <div>
        <h2 className="text-xl font-semibold mb-4">Ações Rápidas</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {quickActions.map((action, index) => {
            const Icon = action.icon;
            return (
              <Card key={index} className="hover:shadow-lg transition-shadow">
                <CardHeader>
                  <div className="flex items-center gap-3">
                    <div className={`p-3 rounded-lg ${action.color}`}>
                      <Icon className="h-6 w-6 text-white" />
                    </div>
                    <div>
                      <CardTitle className="text-lg">{action.title}</CardTitle>
                      <CardDescription>{action.description}</CardDescription>
                    </div>
                  </div>
                </CardHeader>
                <CardContent>
                  <Button asChild className="w-full">
                    <a href={action.href}>Iniciar</a>
                  </Button>
                </CardContent>
              </Card>
            );
          })}
        </div>
      </div>

      {/* Informações Importantes */}
      <Card className="border-yellow-200 bg-yellow-50">
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-yellow-800">
            <AlertTriangle className="h-5 w-5" />
            Informações Importantes
          </CardTitle>
        </CardHeader>
        <CardContent className="text-yellow-700">
          <ul className="space-y-2 text-sm">
            <li>• Este sistema é uma ferramenta de apoio ao diagnóstico médico</li>
            <li>• Os resultados devem sempre ser interpretados por profissionais qualificados</li>
            <li>• Em caso de emergência médica, procure atendimento imediato</li>
            <li>• Mantenha sempre os dados dos pacientes em sigilo</li>
          </ul>
        </CardContent>
      </Card>
    </div>
  );
}
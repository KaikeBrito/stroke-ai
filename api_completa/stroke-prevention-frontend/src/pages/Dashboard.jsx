import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { FileText, Image, TrendingUp, Users, AlertTriangle, CheckCircle } from 'lucide-react';
import { StatusBadge } from '../components/ui/StatusBadge';

export function Dashboard() {
  const stats = [
    {
      title: 'Avaliações Realizadas',
      value: '1,234',
      change: '+12%',
      icon: FileText,
      trend: 'up'
    },
    {
      title: 'Imagens Analisadas',
      value: '567',
      change: '+8%',
      icon: Image,
      trend: 'up'
    },
    {
      title: 'Alto Risco Detectado',
      value: '89',
      change: '-5%',
      icon: AlertTriangle,
      trend: 'down'
    },
    {
      title: 'Casos Normais',
      value: '1,145',
      change: '+15%',
      icon: CheckCircle,
      trend: 'up'
    }
  ];

  const quickActions = [
    {
      title: 'Nova Avaliação de Risco',
      description: 'Avaliar risco de AVC baseado em dados clínicos',
      icon: FileText,
      href: '/risk-assessment',
      color: 'bg-blue-500'
    },
    {
      title: 'Análise de Imagem',
      description: 'Detectar AVC através de tomografia cerebral',
      icon: Image,
      href: '/image-detection',
      color: 'bg-green-500'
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
        {stats.map((stat, index) => {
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
        })}
      </div>

      {/* Ações Rápidas */}
      <div>
        <h2 className="text-xl font-semibold mb-4">Ações Rápidas</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {quickActions.map((action, index) => {
            const Icon = action.icon;
            return (
              <Card key={index} className="hover:shadow-lg transition-shadow cursor-pointer">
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


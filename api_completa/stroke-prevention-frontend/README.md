# StrokeCare - Sistema de Prevenção e Detecção de AVC

Um sistema moderno e responsivo para prevenção e detecção de AVC (Acidente Vascular Cerebral) desenvolvido com React.js e TypeScript, integrado com uma API FastAPI para análise de dados clínicos e imagens de tomografia cerebral.

## 🚀 Funcionalidades

### 📊 Dashboard Principal
- Visão geral do sistema com estatísticas
- Status em tempo real da API e modelos
- Acesso rápido às funcionalidades principais
- Informações importantes sobre o uso médico

### 🩺 Avaliação de Risco de AVC
- Formulário completo para dados do paciente
- Validação em tempo real dos campos
- Análise de probabilidade de AVC
- Fatores de risco detalhados com análise SHAP
- Recomendações personalizadas baseadas no resultado

### 🧠 Detecção por Imagem
- Upload de imagens de tomografia cerebral
- Análise automática com IA
- Detecção de hemorragias e isquemias
- Confiança da predição
- Interface drag-and-drop intuitiva

## 🛠️ Tecnologias Utilizadas

- **React.js 18** - Framework frontend
- **TypeScript** - Tipagem estática (configurado como JavaScript)
- **Vite** - Build tool e dev server
- **Tailwind CSS** - Framework de estilização
- **shadcn/ui** - Componentes de UI modernos
- **Lucide React** - Ícones
- **Axios** - Cliente HTTP
- **React Hook Form** - Gerenciamento de formulários
- **Framer Motion** - Animações

## 📋 Pré-requisitos

- Node.js 18+ 
- pnpm (gerenciador de pacotes)
- Backend FastAPI rodando na porta 8000

## 🚀 Instalação e Execução

### 1. Clone o repositório
```bash
git clone <url-do-repositorio>
cd stroke-prevention-frontend
```

### 2. Instale as dependências
```bash
pnpm install
```

### 3. Configure a API
Certifique-se de que o backend FastAPI está rodando em `http://localhost:8000`

### 4. Execute o projeto
```bash
# Desenvolvimento
pnpm run dev

# Desenvolvimento com acesso externo
pnpm run dev --host

# Build para produção
pnpm run build

# Preview da build
pnpm run preview
```

## 🏗️ Estrutura do Projeto

```
src/
├── components/
│   ├── ui/                 # Componentes base (Button, Input, Card, etc.)
│   │   ├── LoadingSpinner.jsx
│   │   └── StatusBadge.jsx
│   └── layout/             # Componentes de layout
│       ├── Header.jsx
│       ├── Sidebar.jsx
│       └── Layout.jsx
├── pages/                  # Páginas da aplicação
│   ├── Dashboard.jsx
│   ├── RiskAssessment.jsx
│   └── ImageDetection.jsx
├── services/               # Serviços de API
│   └── api.js
├── types/                  # Tipos e constantes
│   └── api.js
├── App.jsx                 # Componente principal
├── App.css                 # Estilos globais
└── main.jsx               # Ponto de entrada
```

## 🎨 Design System

### Paleta de Cores
- **Primária**: Azul médico (#2563eb) - Confiança e profissionalismo
- **Secundária**: Verde saúde (#059669) - Sucesso e bem-estar
- **Alerta**: Vermelho (#dc2626) - Alto risco
- **Aviso**: Amarelo (#d97706) - Atenção

### Componentes
- Cards com elevação sutil
- Botões com estados hover/focus
- Formulários com validação visual
- Badges de status contextuais
- Animações suaves

## 🔌 Integração com Backend

O frontend se comunica com a API FastAPI através dos seguintes endpoints:

- `GET /health` - Status da API
- `GET /features` - Features esperadas pelo modelo
- `POST /predict` - Predição de risco de AVC
- `POST /detection/image` - Detecção por imagem

### Configuração da API
A URL base da API pode ser alterada em `src/services/api.js`:

```javascript
const API_BASE_URL = 'http://localhost:8000';
```

## 📱 Responsividade

O sistema é totalmente responsivo e otimizado para:
- 📱 Mobile (320px+)
- 📱 Tablet (768px+)
- 💻 Desktop (1024px+)
- 🖥️ Large screens (1280px+)

## ♿ Acessibilidade

- Contraste adequado (WCAG AA)
- Navegação por teclado
- Screen reader friendly
- Foco visível em elementos interativos

## 🔒 Considerações de Segurança

- Validação de dados no frontend e backend
- Sanitização de uploads de imagem
- Headers de segurança configurados
- Tratamento seguro de erros

## 🩺 Uso Médico

⚠️ **IMPORTANTE**: Este sistema é uma ferramenta de apoio ao diagnóstico médico e deve ser usado apenas por profissionais qualificados. Os resultados devem sempre ser interpretados por médicos e não substituem o julgamento clínico.

### Recomendações:
- Sempre validar resultados com profissional médico
- Em emergências, procurar atendimento imediato
- Manter sigilo dos dados dos pacientes
- Usar apenas para fins diagnósticos auxiliares

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

## 👥 Equipe

Desenvolvido para auxiliar profissionais de saúde na prevenção e detecção precoce de AVC.

---

**StrokeCare v1.0** - Sistema de Prevenção e Detecção de AVC


# Sistema de Prevenção e Detecção de AVC - Aplicação Integrada

## Descrição

Esta é uma aplicação full-stack completa que integra um frontend React moderno com uma API Flask robusta para prevenção e detecção de AVC (Acidente Vascular Cerebral). A aplicação oferece duas funcionalidades principais:

1. **Detecção por Imagem**: Análise de tomografias cerebrais usando modelos de deep learning
2. **Análise de Risco**: Avaliação do risco de AVC baseada em dados clínicos do paciente

## Funcionalidades

### 🧠 Detecção por Imagem
- Upload de imagens de tomografia cerebral
- Análise automática usando modelos EfficientNet
- Classificação em: Normal, Isquemia ou Hemorragia
- Exibição da confiança da predição

### 📊 Análise de Risco
- Formulário completo com dados clínicos
- Análise usando modelos XGBoost/LightGBM
- Cálculo de probabilidade de AVC
- Identificação dos principais fatores de risco usando SHAP

## Tecnologias Utilizadas

### Frontend
- **React 18** com Vite
- **Tailwind CSS** para estilização
- **shadcn/ui** para componentes
- **Lucide React** para ícones
- Interface responsiva e moderna

### Backend
- **Flask** como framework web
- **TensorFlow/Keras** para modelos de deep learning
- **XGBoost/LightGBM** para modelos de machine learning
- **SHAP** para explicabilidade dos modelos
- **SQLAlchemy** para banco de dados
- **Flask-CORS** para integração frontend-backend

## Estrutura do Projeto

```
stroke-api-integrated/
├── src/
│   ├── api/                    # Módulos da API original
│   ├── models/                 # Modelos ML e arquivos de dados
│   ├── routes/                 # Rotas da API Flask
│   │   ├── detection.py        # Rotas para detecção por imagem
│   │   ├── prevention.py       # Rotas para análise de risco
│   │   └── user.py            # Rotas de usuário
│   ├── static/                # Frontend React compilado
│   ├── database/              # Banco de dados SQLite
│   └── main.py                # Arquivo principal da aplicação
└── README.md                  # Esta documentação
```

## Como Executar

### Pré-requisitos
- Python 3.11+
- Node.js (para o frontend React)
- Dependências Python instaladas

### Instalação das Dependências (Backend)
```bash
pip install flask flask-cors flask-sqlalchemy tensorflow pillow opencv-python numpy scikit-learn xgboost lightgbm shap sqlalchemy
```

### Instalação das Dependências (Frontend)
```bash
cd stroke-frontend-react
pnpm install
```

### Executar a Aplicação (Backend)
```bash
cd stroke-api-integrated/src
python main.py
```

### Executar a Aplicação (Frontend - Desenvolvimento)
```bash
cd stroke-frontend-react
pnpm run dev
```

### Executar a Aplicação (Frontend - Produção)
Para servir o frontend React compilado pelo Flask, você precisa primeiro construir o frontend:
```bash
cd stroke-frontend-react
pnpm run build
```

Em seguida, copie o conteúdo da pasta `dist` para a pasta `static` do seu backend Flask (`stroke-api-integrated/src/static`).

A aplicação estará disponível em: `http://localhost:5000` (se servido pelo Flask) ou `http://localhost:5173` (se servido pelo servidor de desenvolvimento React).

## Endpoints da API

### Detecção por Imagem
- `POST /api/detection/detect` - Análise de imagem de tomografia
- `GET /api/detection/health` - Status da API de detecção
- `GET /api/detection/info` - Informações sobre a API

### Análise de Risco
- `POST /api/predict` - Predição de risco de AVC
- `GET /api/health` - Status da API de prevenção
- `GET /api/features` - Lista de features esperadas

### Usuários
- `GET /api/users` - Listar usuários
- `POST /api/users` - Criar usuário
- `GET /api/users/<id>` - Obter usuário específico
- `PUT /api/users/<id>` - Atualizar usuário
- `DELETE /api/users/<id>` - Deletar usuário

## Características da Integração

### ✅ Frontend React Moderno
- Interface intuitiva com abas para diferentes funcionalidades
- Formulários validados e responsivos
- Feedback visual para o usuário
- Design profissional com Tailwind CSS

### ✅ Backend Flask Robusto
- API RESTful bem estruturada
- Tratamento de erros adequado
- CORS habilitado para integração
- Modelos de ML carregados e otimizados

### ✅ Integração Completa
- Frontend React se comunica diretamente com o backend Flask
- Comunicação via fetch API
- Tratamento de estados de loading
- Exibição de resultados em tempo real

## Modelos de Machine Learning

### Detecção por Imagem
- **Modelo**: EfficientNet fine-tuned
- **Classes**: Normal, Isquemia, Bleeding
- **Entrada**: Imagens 260x260 RGB
- **Saída**: Probabilidades para cada classe

### Análise de Risco
- **Modelo**: XGBoost/LightGBM ensemble
- **Features**: 10 variáveis clínicas
- **Saída**: Probabilidade de AVC (0-1)
- **Explicabilidade**: Valores SHAP para interpretação

## Segurança e Boas Práticas

- Validação de entrada nos formulários
- Sanitização de uploads de imagem
- Tratamento de erros robusto
- CORS configurado adequadamente
- Estrutura modular e escalável

## Próximos Passos

Para deploy em produção, considere:
1. Usar um servidor WSGI como Gunicorn
2. Configurar um proxy reverso (Nginx)
3. Implementar autenticação e autorização
4. Adicionar logging e monitoramento
5. Configurar backup do banco de dados

## Suporte

Esta aplicação integra com sucesso o frontend React com o backend Flask, oferecendo uma experiência completa para análise de AVC tanto por imagem quanto por dados clínicos.


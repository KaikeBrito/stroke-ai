## 📚 Documentação da API

A API segue os padrões REST. A documentação completa e interativa (gerada automaticamente pelo FastAPI) está disponível em **/docs** quando o servidor está rodando (ex: `http://127.0.0.1:8000/docs`).

### Principais Endpoints

#### Autenticação e Usuários (`/auth`)
* `POST /register`: (Protegido) Cria um novo usuário.
* `GET /verify-email`:  (Protegido) Verifica o token enviado por e-mail e ativa a conta do usuário.
* `POST /login`: (Protegido) Autentica um usuário e retorna um token JWT.
* `POST /forgot-password`: (Protegido) Inicia o fluxo de redefinição de senha.
    Envia um e-mail se o usuário existir, mas sempre retorna sucesso para evitar enumeração de e-mails.
* `POST /reset-password`: (Protegido) Verifica o token e atualiza a senha do usuário.
* `GET /history/clinical`: (Protegido) Retorna o histórico de predições clínicas para o usuário autenticado.
* `GET /history/image`: (Protegido) Retorna o histórico de análises de imagem para o usuário autenticado.
* `GET /me`: (Protegido) Retorna os dados do usuário autenticado.


#### Pacientes (`/patients`)
* `GET /search`: (Protegido) Busca pacientes por nome, CPF ou prontuário.


#### Features (`/features`)
* `GET`: Retorna a lista de features que o modelo espera.


#### Saúde da API (`/health`)
* `GET`: Verifica a saúde da API e o status do carregamento dos modelos.


#### Histórico (`/history`)
* `GET /clinical`: (Protegido) Salva o resultado de uma avaliação de risco clínico, associando-a a um paciente. A lógica "Get or Create" é usada para o paciente.
* `GET /image`: (Protegido) Salva o resultado de uma análise de imagem, associando-a a um paciente. A lógica "Get or Create" é usada para o paciente.
* `GET /image/all`: (Protegido) Retorna uma lista de todas as análises de imagem salvas, com os dados do paciente associado incluídos.
* `GET /patient/{patient_id}`: (Protegido) Retorna o histórico de análises de imagem para um paciente específico.
* `GET /clinical/patient/{patient_id}`: (Protegido) Retorna o histórico de avaliações de risco clínico para um paciente específico.


#### Predição Clínica (`/prediction`)
* `POST /predict`: (Protegido) Realiza uma avaliação de risco para um paciente e salva no histórico.


#### Detecção por Imagem (`/detection`)
* `POST /image`: (Protegido) Analisa uma imagem de TC para um paciente e salva no histórico.
* `POST /image/visualize`: (Protegido) Retorna uma imagem com a análise Grad-CAM sobreposta.


#### Dashboard e Relatórios
* `GET /dashboard/statistics`: (Protegido) Retorna as estatísticas de uso da plataforma.
* `GET /reports/patient/{patient_id}`: (Protegido) Gera e baixa um relatório em PDF para um paciente.

---

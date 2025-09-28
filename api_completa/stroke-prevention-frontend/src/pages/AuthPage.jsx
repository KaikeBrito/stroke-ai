import { useState } from 'react';
import { apiService } from '../services/apiService'; // O caminho para este arquivo deve estar correto
import { Lock, UserPlus, Mail, User, LogIn, AlertCircle, LoaderCircle, CheckCircle } from 'lucide-react';

// Um componente simples para ícones nos inputs
const InputIcon = ({ children }) => (
  <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
    {children}
  </div>
);

function LoginForm({ onSwitchToRegister, onLoginSuccess }) {
  const [formData, setFormData] = useState({ username: '', password: '' });
  const [error, setError] = useState(null);
  const [isLoading, setIsLoading] = useState(false);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsLoading(true);
    setError(null);
    try {
      const token = await apiService.login(formData.username, formData.password);
      onLoginSuccess(token);
    } catch (err) {
      setError(err.message || "Falha no login. Verifique suas credenciais.");
    } finally {
      setIsLoading(false);
    }
};
  return (
    <div className="animate-fade-in">
      <h2 className="text-3xl font-bold text-gray-900 dark:text-white">Bem-vindo de Volta!</h2>
      <p className="text-gray-500 dark:text-gray-400 mt-2">Faça login para acessar o painel de controle.</p>
      <form onSubmit={handleSubmit} className="mt-8 space-y-6">
        <div className="relative">
          <InputIcon><User className="h-5 w-5 text-gray-400" /></InputIcon>
          <input
            id="username-login"
            name="username"
            type="text"
            required
            className="w-full pl-10 pr-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 dark:bg-gray-700 dark:border-gray-600 dark:text-white"
            placeholder="Nome de usuário"
            value={formData.username}
            onChange={handleChange}
          />
        </div>
        <div className="relative">
          <InputIcon><Lock className="h-5 w-5 text-gray-400" /></InputIcon>
          <input
            id="password-login"
            name="password"
            type="password"
            required
            className="w-full pl-10 pr-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 dark:bg-gray-700 dark:border-gray-600 dark:text-white"
            placeholder="Senha"
            value={formData.password}
            onChange={handleChange}
          />
        </div>
        {error && (
          <div className="flex items-center text-red-500 text-sm font-medium">
            <AlertCircle className="h-4 w-4 mr-2" /> {error}
          </div>
        )}
        <div>
          <button type="submit" disabled={isLoading} className="w-full flex justify-center py-3 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:bg-blue-400 disabled:cursor-not-allowed">
            {isLoading ? <LoaderCircle className="animate-spin" /> : 'Entrar'}
          </button>
        </div>
        <p className="text-center text-sm text-gray-600 dark:text-gray-300">
          Não tem uma conta?{' '}
          <button type="button" onClick={onSwitchToRegister} className="font-medium text-blue-600 hover:text-blue-500">
            Registre-se
          </button>
        </p>
      </form>
    </div>
  );
}

// Componente para o formulário de Registro
// Nenhuma alteração necessária aqui.
function RegisterForm({ onSwitchToLogin, onLoginSuccess }) {
  const [formData, setFormData] = useState({ username: '', email: '', password: '', full_name: '' });
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);
  const [isLoading, setIsLoading] = useState(false);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsLoading(true);
    setError(null);
    setSuccess(null);
    try {
      // 1. Registra o usuário
      await apiService.register(formData);
      setSuccess("Usuário registrado! Autenticando...");

      // 2. Logo em seguida, faz o login com os mesmos dados
      const token = await apiService.login(formData.username, formData.password);
      
      // 3. Chama a função onLoginSuccess do App.js com o token
      setTimeout(() => {
         onLoginSuccess(token);
      }, 1000); // Pequeno delay para o usuário ver a mensagem

    } catch (err) {
      setError(err.message || "Falha no processo de registro.");
      setIsLoading(false);
    }
  };

  return (
    <div className="animate-fade-in">
      <h2 className="text-3xl font-bold text-gray-900 dark:text-white">Crie sua Conta</h2>
      <p className="text-gray-500 dark:text-gray-400 mt-2">Comece a usar o sistema de detecção de AVC.</p>
      <form onSubmit={handleSubmit} className="mt-8 space-y-6">
        <div className="relative">
          <InputIcon><User className="h-5 w-5 text-gray-400" /></InputIcon>
          <input name="full_name" type="text" required placeholder="Nome Completo" value={formData.full_name} onChange={handleChange} className="w-full pl-10 pr-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 dark:bg-gray-700 dark:border-gray-600 dark:text-white" />
        </div>
        <div className="relative">
          <InputIcon><UserPlus className="h-5 w-5 text-gray-400" /></InputIcon>
          <input name="username" type="text" required placeholder="Nome de usuário" value={formData.username} onChange={handleChange} className="w-full pl-10 pr-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 dark:bg-gray-700 dark:border-gray-600 dark:text-white" />
        </div>
        <div className="relative">
          <InputIcon><Mail className="h-5 w-5 text-gray-400" /></InputIcon>
          <input name="email" type="email" required placeholder="Endereço de e-mail" value={formData.email} onChange={handleChange} className="w-full pl-10 pr-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 dark:bg-gray-700 dark:border-gray-600 dark:text-white" />
        </div>
        <div className="relative">
          <InputIcon><Lock className="h-5 w-5 text-gray-400" /></InputIcon>
          <input name="password" type="password" required placeholder="Senha (mínimo 8 caracteres)" value={formData.password} onChange={handleChange} className="w-full pl-10 pr-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 dark:bg-gray-700 dark:border-gray-600 dark:text-white" />
        </div>
        {error && <div className="flex items-center text-red-500 text-sm font-medium"><AlertCircle className="h-4 w-4 mr-2" /> {error}</div>}
        {success && <div className="flex items-center text-green-500 text-sm font-medium"><CheckCircle className="h-4 w-4 mr-2" /> {success}</div>}
        <div>
          <button type="submit" disabled={isLoading} className="w-full flex justify-center py-3 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:bg-blue-400 disabled:cursor-not-allowed">
            {isLoading ? <LoaderCircle className="animate-spin" /> : 'Registrar'}
          </button>
        </div>
        <p className="text-center text-sm text-gray-600 dark:text-gray-300">
          Já possui uma conta?{' '}
          <button type="button" onClick={onSwitchToLogin} className="font-medium text-blue-600 hover:text-blue-500">
            Faça login
          </button>
        </p>
      </form>
    </div>
  );
}

// Componente Principal da Página de Autenticação
// ATUALIZADO para receber 'onLoginSuccess' como prop
export default function AuthPage({ onLoginSuccess }) {
  const [isLoginView, setIsLoginView] = useState(true);

  // A função local handleLoginSuccess foi REMOVIDA
  // Agora usamos a que é passada via props pelo App.js

  const handleGoogleLogin = () => {
    alert("Funcionalidade de Login com Google a ser implementada!");
  };

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900 flex items-center justify-center p-4">
      <div className="w-full max-w-4xl mx-auto grid lg:grid-cols-2 bg-white dark:bg-gray-800 rounded-2xl shadow-2xl overflow-hidden">
        
        <div className="p-8 md:p-12">
          <div className="mb-8">
            <LogIn className="h-8 w-8 text-blue-600" />
          </div>
          {/* ... */}
          {isLoginView ? (
            <LoginForm onSwitchToRegister={() => setIsLoginView(false)} onLoginSuccess={onLoginSuccess} />
          ) : (
            <RegisterForm onSwitchToLogin={() => setIsLoginView(true)} onLoginSuccess={onLoginSuccess} />
          )}
          {/* ... */}

          <div className="my-6 flex items-center">
            <div className="flex-grow border-t border-gray-300 dark:border-gray-600"></div>
            <span className="flex-shrink mx-4 text-gray-400 text-xs uppercase">Ou</span>
            <div className="flex-grow border-t border-gray-300 dark:border-gray-600"></div>
          </div>
          
          <button
            onClick={handleGoogleLogin}
            className="w-full flex items-center justify-center gap-3 py-2.5 px-4 border border-gray-300 dark:border-gray-600 rounded-md shadow-sm text-sm font-medium text-gray-700 dark:text-gray-200 bg-white dark:bg-gray-700 hover:bg-gray-50 dark:hover:bg-gray-600 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 transition-colors"
          >
            <svg className="h-5 w-5" viewBox="0 0 48 48">
              <path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"></path>
              <path fill="#4285F4" d="M46.98 24.55c0-1.57-.15-3.09-.42-4.55H24v8.51h12.8c-.57 2.73-2.22 4.97-4.79 6.55l7.98 6.19C45.27 36.71 48 31.17 48 24c0-.66-.05-1.32-.15-1.95l-1.02-.5z"></path>
              <path fill="#FBBC05" d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z"></path>
              <path fill="#34A853" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.98-6.19c-2.11 1.45-4.84 2.3-7.91 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"></path>
              <path fill="none" d="M0 0h48v48H0z"></path>
            </svg>
            Continue com Google
          </button>
        </div>

        <div className="hidden lg:block relative">
          <img 
            src="https://images.unsplash.com/photo-1579684385127-1ef15d508118?q=80&w=2080&auto=format&fit=crop" 
            alt="Médicos analisando exame" 
            className="absolute inset-0 w-full h-full object-cover"
          />
          <div className="absolute inset-0 bg-blue-900 bg-opacity-60"></div>
          <div className="relative h-full flex flex-col justify-end p-12 text-white">
            <h3 className="text-3xl font-bold leading-tight">Plataforma de IA para Saúde Cerebral</h3>
            <p className="mt-4 text-blue-200">
              Utilizando tecnologia de ponta para auxiliar no diagnóstico rápido e preciso,
              apoiando profissionais de saúde a salvar vidas.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
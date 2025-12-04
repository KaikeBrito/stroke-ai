import { useState, useEffect } from 'react';
import { apiService } from '../services/apiService'; // Certifique-se que o caminho está correto
import { Lock, UserPlus, Mail, User, LogIn, AlertCircle, LoaderCircle, CheckCircle, Eye, EyeOff } from 'lucide-react';

// --- HELPER COMPONENT ---
const InputIcon = ({ children }) => (
  <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
    {children}
  </div>
);

// --- PASSWORD INPUT COMPONENT (NOVO) ---
// Este componente gerencia a visibilidade da senha internamente
const PasswordInput = ({ id, name, value, onChange, placeholder, disabled, required = true }) => {
  const [showPassword, setShowPassword] = useState(false);

  return (
    <div className="relative">
      <InputIcon><Lock className="h-5 w-5 text-gray-400" /></InputIcon>
      
      <input
        id={id}
        name={name}
        type={showPassword ? "text" : "password"} 
        required={required}
        disabled={disabled}
        className="w-full pl-10 pr-10 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 dark:bg-gray-700 dark:border-gray-600 dark:text-white transition-colors"
        placeholder={placeholder}
        value={value}
        onChange={onChange}
      />
      
      <button
        type="button" // Importante para não submeter o formulário ao clicar
        onClick={() => setShowPassword(!showPassword)}
        className="absolute inset-y-0 right-0 pr-3 flex items-center text-gray-400 hover:text-gray-600 dark:hover:text-gray-300 focus:outline-none cursor-pointer"
        tabIndex="-1" 
      >
        {showPassword ? (
          <EyeOff className="h-5 w-5" />
        ) : (
          <Eye className="h-5 w-5" />
        )}
      </button>
    </div>
  );
};

// --- LOGIN FORM COMPONENT ---
function LoginForm({ onSwitchToRegister, onSwitchToForgotPassword, onLoginSuccess }) {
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
      const tokenData = await apiService.login(formData.username, formData.password);
      onLoginSuccess(tokenData);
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
          <input id="username-login" name="username" type="text" required className="w-full pl-10 pr-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 dark:bg-gray-700 dark:border-gray-600 dark:text-white" placeholder="Nome de usuário" value={formData.username} onChange={handleChange} />
        </div>
        
        {/* INPUT DE SENHA COM VISUALIZAÇÃO */}
        <PasswordInput 
          id="password-login"
          name="password"
          placeholder="Senha"
          value={formData.password}
          onChange={handleChange}
          disabled={isLoading}
        />

        {error && <div className="flex items-center text-red-500 text-sm font-medium"><AlertCircle className="h-4 w-4 mr-2" /> {error}</div>}
        <div>
          <button type="submit" disabled={isLoading} className="w-full flex justify-center py-3 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:bg-blue-400 disabled:cursor-not-allowed">
            {isLoading ? <LoaderCircle className="animate-spin" /> : 'Entrar'}
          </button>
        </div>
        <div className="mt-6 space-y-4 text-center text-sm">
          <div>
            <button
              type="button"
              onClick={onSwitchToForgotPassword}
              className="font-medium text-blue-600 hover:text-blue-500 dark:text-blue-400 dark:hover:text-blue-300 transition-colors duration-200"
            >
              Esqueci minha senha
            </button>
          </div>

          <div className="text-gray-600 dark:text-gray-300">
            <span>Não tem uma conta? </span>
            <button
              type="button"
              onClick={onSwitchToRegister}
              className="font-medium text-blue-600 hover:text-blue-500 dark:text-blue-400 dark:hover:text-blue-300 transition-colors duration-200"
            >
              Registre-se agora
            </button>
          </div>
        </div>
      </form>
    </div>
  );
}


// --- REGISTRATION FORM COMPONENT ---
function RegisterForm({ onSwitchToLogin }) {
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
        const response = await apiService.register(formData);
        setSuccess(response.message || "Registro realizado com sucesso! Verifique seu e-mail para ativar a conta.");
        
        setTimeout(() => {
          onSwitchToLogin(); // Redireciona para a tela de login para que o usuário possa entrar após verificar o e-mail
        }, 4000);
  
      } catch (err) {
        setError(err.message || "Falha no processo de registro.");
      } finally {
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
          
          {/* INPUT DE SENHA COM VISUALIZAÇÃO */}
          <PasswordInput 
            name="password"
            placeholder="Senha"
            value={formData.password}
            onChange={handleChange}
            disabled={isLoading}
          />

          {error && <div className="flex items-center text-red-500 text-sm font-medium"><AlertCircle className="h-4 w-4 mr-2" /> {error}</div>}
          {success && <div className="flex items-center text-green-500 text-sm font-medium"><CheckCircle className="h-4 w-4 mr-2" /> {success}</div>}
          <div>
            <button type="submit" disabled={isLoading || success} className="w-full flex justify-center py-3 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:bg-blue-400 disabled:cursor-not-allowed">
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

// --- FORGOT PASSWORD FORM COMPONENT ---
function ForgotPasswordForm({ onSwitchToLogin }) {
    const [email, setEmail] = useState('');
    const [error, setError] = useState(null);
    const [success, setSuccess] = useState(null);
    const [isLoading, setIsLoading] = useState(false);
  
    const handleSubmit = async (e) => {
      e.preventDefault();
      setIsLoading(true);
      setError(null);
      setSuccess(null);
      try {
        const response = await apiService.forgotPassword(email);
        setSuccess(response.message || "Se uma conta com este e-mail existir, um link foi enviado.");
      } catch (err) {
        setError(err.message || "Ocorreu um erro. Tente novamente.");
      } finally {
        setIsLoading(false);
      }
    };
  
    return (
      <div className="animate-fade-in">
        <h2 className="text-3xl font-bold text-gray-900 dark:text-white">Recuperar Senha</h2>
        <p className="text-gray-500 dark:text-gray-400 mt-2">Digite seu e-mail para receber um link de redefinição.</p>
        <form onSubmit={handleSubmit} className="mt-8 space-y-6">
          <div className="relative">
            <InputIcon><Mail className="h-5 w-5 text-gray-400" /></InputIcon>
            <input id="email-forgot" name="email" type="email" required className="w-full pl-10 pr-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 dark:bg-gray-700 dark:border-gray-600 dark:text-white" placeholder="Endereço de e-mail" value={email} onChange={(e) => setEmail(e.target.value)} />
          </div>
          {error && <div className="flex items-center text-red-500 text-sm font-medium"><AlertCircle className="h-4 w-4 mr-2" /> {error}</div>}
          {success && <div className="flex items-center text-green-500 text-sm font-medium"><CheckCircle className="h-4 w-4 mr-2" /> {success}</div>}
          <div>
            <button type="submit" disabled={isLoading || success} className="w-full flex justify-center py-3 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:bg-blue-400 disabled:cursor-not-allowed">
              {isLoading ? <LoaderCircle className="animate-spin" /> : 'Enviar Link de Recuperação'}
            </button>
          </div>
          <p className="text-center text-sm">
            <button type="button" onClick={onSwitchToLogin} className="font-medium text-blue-600 hover:text-blue-500">
              Voltar para o login
            </button>
          </p>
        </form>
      </div>
    );
}

// --- RESET PASSWORD FORM COMPONENT ---
function ResetPasswordForm({ token, onSwitchToLogin }) {
    const [formData, setFormData] = useState({ newPassword: '', confirmPassword: '' });
    const [error, setError] = useState(null);
    const [success, setSuccess] = useState(null);
    const [isLoading, setIsLoading] = useState(false);
  
    const handleChange = (e) => {
      const { name, value } = e.target;
      setFormData(prev => ({ ...prev, [name]: value }));
    };
  
    const handleSubmit = async (e) => {
      e.preventDefault();
      if (formData.newPassword !== formData.confirmPassword) {
        setError("As senhas não coincidem.");
        return;
      }
      setIsLoading(true);
      setError(null);
      setSuccess(null);
      try {
        await apiService.resetPassword(token, formData.newPassword);
        setSuccess("Senha redefinida com sucesso! Redirecionando para o login...");
        setTimeout(() => {
          onSwitchToLogin();
        }, 3000);
      } catch (err) {
        setError(err.message || "Falha ao redefinir a senha. O token pode ser inválido ou ter expirado.");
      } finally {
        setIsLoading(false);
      }
    };
  
    return (
      <div className="animate-fade-in">
        <h2 className="text-3xl font-bold text-gray-900 dark:text-white">Definir Nova Senha</h2>
        <p className="text-gray-500 dark:text-gray-400 mt-2">Crie uma nova senha forte para sua conta.</p>
        <form onSubmit={handleSubmit} className="mt-8 space-y-6">
          
          {/* INPUT DE NOVA SENHA */}
          <PasswordInput 
            name="newPassword"
            placeholder="Nova Senha"
            value={formData.newPassword}
            onChange={handleChange}
            disabled={isLoading}
          />
          
          {/* INPUT DE CONFIRMAÇÃO DE SENHA */}
          <PasswordInput 
            name="confirmPassword"
            placeholder="Confirme a Nova Senha"
            value={formData.confirmPassword}
            onChange={handleChange}
            disabled={isLoading}
          />

          {error && <div className="flex items-center text-red-500 text-sm font-medium"><AlertCircle className="h-4 w-4 mr-2" /> {error}</div>}
          {success && <div className="flex items-center text-green-500 text-sm font-medium"><CheckCircle className="h-4 w-4 mr-2" /> {success}</div>}
          <div>
            <button type="submit" disabled={isLoading || success} className="w-full flex justify-center py-3 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:bg-blue-400 disabled:cursor-not-allowed">
              {isLoading ? <LoaderCircle className="animate-spin" /> : 'Redefinir Senha'}
            </button>
          </div>
        </form>
      </div>
    );
}


function EmailVerification({ token, onVerificationSuccess, onVerificationFail }) {
  const [status, setStatus] = useState('verifying'); // 'verifying', 'success', 'error'
  const [message, setMessage] = useState('Verificando sua conta...');

  useEffect(() => {
    if (!token) {
      setStatus('error');
      setMessage('Token de verificação não encontrado.');
      return;
    }

    const verifyToken = async () => {
      try {
        const response = await apiService.verifyEmail(token);
        setStatus('success');
        setMessage(response.message || 'E-mail verificado com sucesso! Redirecionando para o login...');
        
        // Aguarda um pouco para o usuário ler a mensagem e depois redireciona
        setTimeout(() => {
          onVerificationSuccess();
        }, 3000);

      } catch (err) {
        setStatus('error');
        setMessage(err.message || 'Falha na verificação. O token pode ser inválido ou ter expirado.');
        
        // Permite que o usuário tente ir para o login manualmente
        setTimeout(() => {
            onVerificationFail();
        }, 5000);
      }
    };

    verifyToken();
  }, [token, onVerificationSuccess, onVerificationFail]);

  return (
    <div className="animate-fade-in text-center">
      {status === 'verifying' && <LoaderCircle className="h-8 w-8 mx-auto animate-spin text-blue-600" />}
      {status === 'success' && <CheckCircle className="h-8 w-8 mx-auto text-green-500" />}
      {status === 'error' && <AlertCircle className="h-8 w-8 mx-auto text-red-500" />}
      <p className="mt-4 text-lg font-medium text-gray-800 dark:text-gray-200">{message}</p>
    </div>
  );
}

// --- DENTRO DO COMPONENTE AuthPage ---
export default function AuthPage({ onLoginSuccess }) {
  // ADICIONE 'emailVerification' ÀS POSSÍVEIS VIEWS
  const [view, setView] = useState('login'); // 'login', 'register', 'forgotPassword', 'resetPassword', 'emailVerification'
  
  // O token pode ser tanto para reset quanto para verificação
  const [actionToken, setActionToken] = useState(null);

  // useEffect ATUALIZADO
  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const token = params.get('token');
    const path = window.location.pathname;

    if (token) {
      setActionToken(token);
      // Limpa a URL para não deixar o token visível
      window.history.pushState({}, '', window.location.pathname.split('?')[0]); 

      if (path.includes('/reset-password')) {
        setView('resetPassword');
      } else if (path.includes('/verify-email')) {
        setView('emailVerification');
      }
    }
  }, []);

  const handleGoogleLogin = () => {
    alert("Funcionalidade de Login com Google a ser implementada!");
  };

  // renderView ATUALIZADO
  const renderView = () => {
    switch (view) {
      case 'register':
        return <RegisterForm onSwitchToLogin={() => setView('login')} />;
      case 'forgotPassword':
        return <ForgotPasswordForm onSwitchToLogin={() => setView('login')} />;
      case 'resetPassword':
        return <ResetPasswordForm token={actionToken} onSwitchToLogin={() => setView('login')} />;
      // NOVO CASO PARA VERIFICAÇÃO DE E-MAIL
      case 'emailVerification':
        return (
          <EmailVerification 
            token={actionToken}
            onVerificationSuccess={() => setView('login')}
            onVerificationFail={() => setView('login')} // Volta ao login mesmo em caso de falha
          />
        );
      case 'login':
      default:
        return (
          <LoginForm 
            onSwitchToRegister={() => setView('register')} 
            onSwitchToForgotPassword={() => setView('forgotPassword')} 
            onLoginSuccess={onLoginSuccess} 
          />
        );
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900 flex items-center justify-center p-4">
      <div className="w-full max-w-4xl mx-auto grid lg:grid-cols-2 bg-white dark:bg-gray-800 rounded-2xl shadow-2xl overflow-hidden">
        
        <div className="p-8 md:p-12">
          <div className="mb-8">
            <LogIn className="h-8 w-8 text-blue-600" />
          </div>
          
          {renderView()}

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
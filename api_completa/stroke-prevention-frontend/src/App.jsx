// src/App.js

import { useState, useEffect } from 'react';
import { Layout } from './components/layout/Layout';
import { Dashboard } from './pages/Dashboard';
import { RiskAssessment } from './pages/RiskAssessment';
import { ImageDetection } from './pages/ImageDetection';
import { AnalysisHistory } from './pages/AnalysisHistory';
import { SettingsPage } from './pages/SettingsPage';
import AuthPage from './pages/AuthPage';
import './App.css';
import { apiService } from './services/apiService';

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [user, setUser] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [currentPage, setCurrentPage] = useState('dashboard');

  // 1. Efeito para verificar o token no carregamento inicial
  useEffect(() => {
    const checkAuth = async () => {
      const token = localStorage.getItem('authToken');
      if (token) {
        try {
          const userData = await apiService.getCurrentUser(); 
          setUser(userData);
          setIsAuthenticated(true);
        } catch (error) {
          localStorage.removeItem('authToken');
          console.error("Sessão inválida:", error);
        }
      }
      setIsLoading(false);
    };
    checkAuth();
  }, []);

  // 2. Lógica de roteamento, agora só executa se autenticado
  useEffect(() => {
    if (!isAuthenticated) return; 

    const handleRouteChange = () => {
      const path = window.location.pathname;
      if (path === '/risk-assessment') {
        setCurrentPage('risk-assessment');
      } else if (path === '/image-detection') {
        setCurrentPage('image-detection');
      } else if (path === '/history') {
        setCurrentPage('history');
      } else if (path === '/settings') {
        setCurrentPage('settings');
      } else {
        setCurrentPage('dashboard');
      }
    };

    handleRouteChange()
    window.addEventListener('popstate', handleRouteChange);
    return () => window.removeEventListener('popstate', handleRouteChange);
  }, [isAuthenticated]); 

  useEffect(() => {
    if (!isAuthenticated) return;

    const handleLinkClick = (e) => {
      const link = e.target.closest('a');
      if (link && link.href.startsWith(window.location.origin)) {
        e.preventDefault();
        const path = new URL(link.href).pathname;
        window.history.pushState({}, '', path);
        
        if (path === '/risk-assessment') {
          setCurrentPage('risk-assessment');
        } else if (path === '/image-detection') {
          setCurrentPage('image-detection');
        } else if (path === '/history') {
          setCurrentPage('history');
        } else if (path === '/settings') {
          setCurrentPage('settings');
        } else {
          setCurrentPage('dashboard');
        }
      }
    };

    document.addEventListener('click', handleLinkClick);
    return () => document.removeEventListener('click', handleLinkClick);
  }, [isAuthenticated]);

  const handleLoginSuccess = async (token) => {
    try {
      console.log('Token recebido:', token);
      
      localStorage.setItem('authToken', token);
      
      const userData = await apiService.getCurrentUser();
      console.log('Dados do usuário buscados com sucesso:', userData);
      
      setUser(userData);
      setIsAuthenticated(true);
      
      setCurrentPage('dashboard');
      window.history.pushState({}, '', '/');

    } catch (error) {
      console.error("Falha no processo de login ou busca de usuário:", error);
      handleLogout();
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('authToken');
    setIsAuthenticated(false);
    window.history.pushState({}, '', '/');
  };

  const renderCurrentPage = () => {
    switch (currentPage) {
      case 'risk-assessment':
        return <RiskAssessment />;
      case 'image-detection':
        return <ImageDetection />;
      case 'history':
        return <AnalysisHistory />;
      case 'settings':
        return <SettingsPage />;
      case 'dashboard':
      default:
        return <Dashboard />;
    }
  };

  // Enquanto verifica o token, mostre um loader
  if (isLoading) {
    return <div className="min-h-screen flex items-center justify-center">Carregando...</div>;
  }

  // Se não estiver autenticado, mostre a página de login/registro
  if (!isAuthenticated) {
    return <AuthPage onLoginSuccess={handleLoginSuccess} />;
  }

  // Se estiver autenticado, mostre o layout principal da aplicação
  return (
    <Layout onLogout={handleLogout} user={user}>
      {renderCurrentPage()}
    </Layout>
  );
}

export default App;
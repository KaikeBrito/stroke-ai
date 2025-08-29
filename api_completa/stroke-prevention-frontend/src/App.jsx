import { useState, useEffect } from 'react';
import { Layout } from './components/layout/Layout';
import { Dashboard } from './pages/Dashboard';
import { RiskAssessment } from './pages/RiskAssessment';
import { ImageDetection } from './pages/ImageDetection';
import './App.css';

function App() {
  const [currentPage, setCurrentPage] = useState('dashboard');

  // Simular roteamento simples baseado na URL
  useEffect(() => {
    const path = window.location.pathname;
    if (path === '/risk-assessment') {
      setCurrentPage('risk-assessment');
    } else if (path === '/image-detection') {
      setCurrentPage('image-detection');
    } else {
      setCurrentPage('dashboard');
    }

    // Listener para mudanças na URL
    const handlePopState = () => {
      const newPath = window.location.pathname;
      if (newPath === '/risk-assessment') {
        setCurrentPage('risk-assessment');
      } else if (newPath === '/image-detection') {
        setCurrentPage('image-detection');
      } else {
        setCurrentPage('dashboard');
      }
    };

    window.addEventListener('popstate', handlePopState);
    return () => window.removeEventListener('popstate', handlePopState);
  }, []);

  // Interceptar cliques em links para navegação SPA
  useEffect(() => {
    const handleLinkClick = (e) => {
      const link = e.target.closest('a');
      if (link && link.href && link.href.startsWith(window.location.origin)) {
        e.preventDefault();
        const path = new URL(link.href).pathname;
        window.history.pushState({}, '', path);
        
        if (path === '/risk-assessment') {
          setCurrentPage('risk-assessment');
        } else if (path === '/image-detection') {
          setCurrentPage('image-detection');
        } else {
          setCurrentPage('dashboard');
        }
      }
    };

    document.addEventListener('click', handleLinkClick);
    return () => document.removeEventListener('click', handleLinkClick);
  }, []);

  const renderCurrentPage = () => {
    switch (currentPage) {
      case 'risk-assessment':
        return <RiskAssessment />;
      case 'image-detection':
        return <ImageDetection />;
      default:
        return <Dashboard />;
    }
  };

  return (
    <Layout>
      {renderCurrentPage()}
    </Layout>
  );
}

export default App;

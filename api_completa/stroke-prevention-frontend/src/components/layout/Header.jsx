import { LogOut, Menu, User, BrainCircuit , X } from 'lucide-react';
import { Button } from '../ui/button';

export function Header({ onMenuToggle, isMenuOpen, onLogout, user }) {
  return (
    <header className="sticky top-0 z-50 bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700 shadow-sm">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          
          {/* Lado Esquerdo: Logo e Título */}
          <div className="flex items-center gap-4">
            {/* Botão de Menu para Mobile */}
            <Button
              variant="ghost"
              size="icon"
              className="md:hidden"
              onClick={onMenuToggle}
            >
              <span className="sr-only">Abrir ou fechar menu</span>
              {isMenuOpen ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
            </Button>

            {/* Logo e Nome do Sistema */}
            <div className="flex items-center gap-2">
              <div className="bg-blue-600 rounded-lg p-2">
                <BrainCircuit className="h-6 w-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-gray-900 dark:text-white">Stroke AI</h1>
                <p className="text-xs text-gray-500 dark:text-gray-400 hidden sm:block">
                  Sistema de Detecção de AVC
                </p>
              </div>
            </div>
          </div>

          {/* Lado Direito: Status, Usuário e Logout */}
          <div className="flex items-center gap-4">
            {/* Status da API */}
            <div className="hidden sm:flex items-center gap-2">
              <div className="h-2 w-2 bg-green-500 rounded-full animate-pulse"></div>
              <span className="text-sm text-gray-500 dark:text-gray-400">API Online</span>
            </div>

            {/* Divisor Visual */}
            <div className="hidden sm:block w-px h-6 bg-gray-200 dark:bg-gray-700"></div>

            {/* Informações do Usuário */}
            <div className="flex items-center gap-2">
              <User className="h-5 w-5 text-gray-500 dark:text-gray-400" />
              <span className="text-sm font-medium text-gray-700 dark:text-gray-300">
                {/* Nome do usuário vindo da prop 'user' */}
                {user?.full_name || 'Usuário'}
              </span>
            </div>

            {/* Botão de Logout */}
            <Button variant="ghost" size="sm" onClick={onLogout}>
              <LogOut className="mr-2 h-4 w-4" />
              Sair
            </Button>
          </div>
        </div>
      </div>
    </header>
  );
}
// src/components/layout/Sidebar.js

import { Home, FileText, Image, History, Settings } from 'lucide-react';
import { Button } from '../ui/button';
import { cn } from '../../lib/utils';

const navigation = [
  { name: 'Dashboard', href: '/', icon: Home },
  { name: 'Avaliação de Risco', href: '/risk-assessment', icon: FileText },
  { name: 'Detecção por Imagem', href: '/image-detection', icon: Image },
  { name: 'Histórico', href: '/history', icon: History },
  { name: 'Configurações', href: '/settings', icon: Settings },
];

export function Sidebar({ isOpen, currentPath = '/' }) {
  return (
    // A sidebar agora é fixa e posicionada abaixo do header (top-16)
    <aside className={cn(
      "fixed inset-y-0 left-0 z-40 w-64 bg-white border-r border-border transform transition-transform duration-200 ease-in-out",
      "md:translate-x-0",
      "top-16",
      isOpen ? "translate-x-0" : "-translate-x-full" 
      )}>
      {/* Este div interno agora controla o scroll do conteúdo da sidebar */}
      <div className="flex flex-col h-full overflow-y-auto">
        {/* Navegação principal */}
        <nav className="flex-1 px-4 py-6 space-y-2">
          {navigation.map((item) => {
            const Icon = item.icon;
            const isActive = currentPath === item.href;
            
            return (
              <Button
                key={item.name}
                variant={isActive ? "default" : "ghost"}
                className={cn(
                  "w-full justify-start gap-3 h-11",
                  isActive && "bg-primary text-primary-foreground"
                )}
                asChild
              >
                <a href={item.href}>
                  <Icon className="h-5 w-5" />
                  {item.name}
                </a>
              </Button>
            );
          })}
        </nav>

        {/* Rodapé da sidebar */}
        <div className="p-4 border-t border-border mt-auto">
          <div className="text-xs text-muted-foreground text-center">
            <p>StrokeCare v1.0</p>
            <p>Sistema Médico</p>
          </div>
        </div>
      </div>
    </aside>
  );
}
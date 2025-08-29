import { Heart, Menu, X } from 'lucide-react';
import { Button } from '../ui/button';
import { useState } from 'react';

export function Header({ onMenuToggle, isMenuOpen }) {
  return (
    <header className="bg-white border-b border-border shadow-sm">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          {/* Logo e título */}
          <div className="flex items-center gap-3">
            <Button
              variant="ghost"
              size="sm"
              className="md:hidden"
              onClick={onMenuToggle}
            >
              {isMenuOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
            </Button>
            
            <div className="flex items-center gap-2">
              <div className="bg-primary rounded-lg p-2">
                <Heart className="h-6 w-6 text-primary-foreground" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-foreground">StrokeCare</h1>
                <p className="text-xs text-muted-foreground hidden sm:block">
                  Sistema de Prevenção e Detecção de AVC
                </p>
              </div>
            </div>
          </div>

          {/* Status da API */}
          <div className="flex items-center gap-4">
            <div className="hidden sm:flex items-center gap-2">
              <div className="h-2 w-2 bg-green-500 rounded-full animate-pulse"></div>
              <span className="text-sm text-muted-foreground">API Online</span>
            </div>
          </div>
        </div>
      </div>
    </header>
  );
}


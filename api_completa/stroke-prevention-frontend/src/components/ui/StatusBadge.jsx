import { Badge } from './badge';
import { AlertTriangle, CheckCircle, XCircle, Info } from 'lucide-react';

export function StatusBadge({ status, children, className = '' }) {
  const statusConfig = {
    success: {
      variant: 'default',
      icon: CheckCircle,
      className: 'bg-green-100 text-green-800 border-green-200 dark:bg-green-900/30 dark:text-green-300 dark:border-green-800'
    },
    warning: {
      variant: 'secondary',
      icon: AlertTriangle,
      className: 'bg-yellow-100 text-yellow-800 border-yellow-200 dark:bg-yellow-900/30 dark:text-yellow-300 dark:border-yellow-800'    },
    error: {
      variant: 'destructive',
      icon: XCircle,
      className: 'bg-red-100 text-red-800 border-red-200 dark:bg-red-900/30 dark:text-red-300 dark:border-red-800'    },
    info: {
      variant: 'outline',
      icon: Info,
      className: 'bg-blue-100 text-blue-800 border-blue-200'
    }
  };

  const config = statusConfig[status] || statusConfig.info;
  const Icon = config.icon;

  return (
    <Badge 
      variant={config.variant} 
      className={`flex items-center gap-1 border ${config.className} ${className}`}
    >
      <Icon className="h-3 w-3" />
      {children}
    </Badge>
  );
}


import { Database, Network } from 'lucide-react';
import { Button } from '@/components/ui/button';
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from '@/components/ui/tooltip';

export function ViewPanel() {
  const handleVectorDB = () => {
    console.log('VectorDB clicked');
  };

  const handleGraphDB = () => {
    console.log('GraphDB clicked');
  };

  return (
    <div className="rounded-lg border bg-card p-3 shadow-sm">
      <h4 className="mb-2 text-xs font-medium text-muted-foreground">View</h4>
      <div className="flex gap-2">
        <Tooltip>
          <TooltipTrigger asChild>
            <Button
              variant="outline"
              size="sm"
              className="h-8 gap-1.5 text-xs"
              onClick={handleVectorDB}
            >
              <Database className="h-3.5 w-3.5" />
              VectorDB
            </Button>
          </TooltipTrigger>
          <TooltipContent>View vector database</TooltipContent>
        </Tooltip>

        <Tooltip>
          <TooltipTrigger asChild>
            <Button
              variant="outline"
              size="sm"
              className="h-8 gap-1.5 text-xs"
              onClick={handleGraphDB}
            >
              <Network className="h-3.5 w-3.5" />
              GraphDB
            </Button>
          </TooltipTrigger>
          <TooltipContent>View graph database</TooltipContent>
        </Tooltip>
      </div>
    </div>
  );
}

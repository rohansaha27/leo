import { useState, useRef } from 'react';
import { Trash2, FileText, PanelLeftClose, PanelLeft, Upload } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { ScrollArea } from '@/components/ui/scroll-area';
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from '@/components/ui/alert-dialog';
import type { Document } from '@/types/leo';
import { cn } from '@/lib/utils';

interface SidebarProps {
  documents: Document[];
  onDeleteDocument: (id: string) => void;
  onClearAll: () => void;
  onUploadDocument: (file: File) => void;
  isCollapsed: boolean;
  onToggleCollapse: () => void;
}

export function Sidebar({ 
  documents, 
  onDeleteDocument, 
  onClearAll, 
  onUploadDocument,
  isCollapsed,
  onToggleCollapse 
}: SidebarProps) {
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      onUploadDocument(file);
      e.target.value = '';
    }
  };

  const handleUploadClick = () => {
    fileInputRef.current?.click();
  };

  if (isCollapsed) {
    return (
      <div className="flex h-full w-14 flex-col items-center border-r border-border py-4">
        <Button
          variant="ghost"
          size="icon"
          onClick={onToggleCollapse}
          className="mb-4"
        >
          <PanelLeft className="h-5 w-5" />
        </Button>
      </div>
    );
  }

  return (
    <div className="flex h-full w-64 flex-col border-r border-border p-4">
      {/* Header with Logo and Toggle */}
      <div className="mb-6 flex items-center justify-between">
        <span className="text-lg font-semibold text-foreground">Leo</span>
        <Button
          variant="ghost"
          size="icon"
          onClick={onToggleCollapse}
          className="h-8 w-8"
        >
          <PanelLeftClose className="h-4 w-4" />
        </Button>
      </div>

      {/* Upload Button */}
      <input
        type="file"
        ref={fileInputRef}
        onChange={handleFileChange}
        className="hidden"
        accept=".pdf,.txt,.md,.doc,.docx"
      />
      <Button
        variant="outline"
        className="mb-2 w-full justify-start"
        onClick={handleUploadClick}
      >
        <Upload className="mr-2 h-4 w-4" />
        Upload document
      </Button>

      {/* Database Buttons */}
      <div className="mb-4 flex gap-2">
        <Button
          variant="outline"
          className="flex-1"
          onClick={() => window.open(import.meta.env.VITE_VECTOR_DB_VIEW, '_blank')}
        >
          VectorDB
        </Button>
        <Button
          variant="outline"
          className="flex-1"
          onClick={() => window.open(import.meta.env.VITE_GRAPH_DB_VIEW, '_blank')}
        >
          GraphDB
        </Button>
      </div>

      {/* Docs Section */}
      <div className="mb-3">
        <h3 className="text-xs font-medium uppercase tracking-wider text-muted-foreground">
          Docs
        </h3>
      </div>

      {/* Document List */}
      <ScrollArea className="flex-1 -mx-2">
        <div className="space-y-1 px-2">
          {documents.length === 0 ? (
            <p className="py-4 text-center text-sm text-muted-foreground">
              No documents
            </p>
          ) : (
            documents.map((doc) => (
              <div
                key={doc.id}
                className="group flex items-center justify-between rounded-lg p-2.5 transition-colors hover:bg-accent"
              >
                <div className="flex items-center gap-2.5 min-w-0">
                  <FileText className="h-4 w-4 shrink-0 text-muted-foreground" />
                  <span className="truncate text-sm">{doc.name}</span>
                </div>
                <Button
                  variant="ghost"
                  size="icon"
                  className="h-7 w-7 opacity-0 transition-opacity group-hover:opacity-100"
                  onClick={() => onDeleteDocument(doc.id)}
                >
                  <Trash2 className="h-3.5 w-3.5 text-muted-foreground hover:text-destructive" />
                </Button>
              </div>
            ))
          )}
        </div>
      </ScrollArea>

      {/* Clear All Button */}
      <div className="mt-4">
        <AlertDialog>
          <AlertDialogTrigger asChild>
            <Button
              variant="outline"
              className="w-full justify-start text-muted-foreground hover:text-destructive hover:border-destructive"
              disabled={documents.length === 0}
            >
              <Trash2 className="mr-2 h-4 w-4" />
              Clear all
            </Button>
          </AlertDialogTrigger>
          <AlertDialogContent>
            <AlertDialogHeader>
              <AlertDialogTitle>Clear all documents?</AlertDialogTitle>
              <AlertDialogDescription>
                This will remove all documents from the list. This action cannot be undone.
              </AlertDialogDescription>
            </AlertDialogHeader>
            <AlertDialogFooter>
              <AlertDialogCancel>Cancel</AlertDialogCancel>
              <AlertDialogAction
                onClick={onClearAll}
                className="bg-destructive text-destructive-foreground hover:bg-destructive/90"
              >
                Clear all
              </AlertDialogAction>
            </AlertDialogFooter>
          </AlertDialogContent>
        </AlertDialog>
      </div>
    </div>
  );
}

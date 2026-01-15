import { useState, useEffect } from 'react';
import { Sidebar } from '@/components/leo/Sidebar';
import { ChatPanel } from '@/components/leo/ChatPanel';
import type { Document, Message } from '@/types/leo';

export default function Index() {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [messages, setMessages] = useState<Message[]>([]);
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [isTyping, setIsTyping] = useState(false);

  // Fetch documents on mount
  useEffect(() => {
    fetchDocuments();
  }, []);

  const fetchDocuments = async () => {
    try {
      const response = await fetch('http://localhost:8000/documents');
      if (response.ok) {
        const data = await response.json();
        setDocuments(data.documents);
      }
    } catch (error) {
      console.error('Error fetching documents:', error);
    }
  };

  const handleDeleteDocument = async (id: string) => {
    try {
      const response = await fetch(`http://localhost:8000/documents/${id}`, {
        method: 'DELETE',
      });

      if (!response.ok) {
        throw new Error('Failed to delete document');
      }

      // Refresh document list from server
      await fetchDocuments();
    } catch (error) {
      console.error('Error deleting document:', error);
    }
  };

  const handleClearAll = async () => {
    try {
      // Call backend to clear all data from databases
      const response = await fetch('http://localhost:8000/clear', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error('Failed to clear data');
      }

      // Clear documents from UI and refresh list
      setDocuments([]);
      setMessages([]);
      await fetchDocuments();
    } catch (error) {
      console.error('Error clearing data:', error);
    }
  };

  const handleUploadDocument = async (file: File) => {
    const newDoc: Document = {
      id: Date.now().toString(),
      name: file.name,
      status: 'Processing',
    };
    setDocuments((prev) => [...prev, newDoc]);

    try {
      // Create FormData and upload file to backend
      const formData = new FormData();
      formData.append('file', file);
      
      // Upload file to backend - this also automatically inserts into RAG
      const uploadResponse = await fetch('http://localhost:8000/upload', {
        method: 'POST',
        body: formData,
      });

      if (!uploadResponse.ok) {
        throw new Error('Upload failed');
      }

      // Refresh document list from server
      await fetchDocuments();
    } catch (error) {
      console.error('Error uploading document:', error);
      // Update document status to Error
      setDocuments((prev) =>
        prev.map((doc) =>
          doc.id === newDoc.id ? { ...doc, status: 'Error' } : doc
        )
      );
    }
  };

  const handleSendMessage = async (content: string) => {
    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content,
    };

    setMessages((prev) => [...prev, userMessage]);
    setIsTyping(true);

    try {
      // Call backend query API
      const response = await fetch('http://localhost:8000/query', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: content,
          include_steps: false,
        }),
      });

      if (!response.ok) {
        throw new Error('Query failed');
      }

      const data = await response.json();
      
      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: data.answer,
      };
      setIsTyping(false);
      setMessages((prev) => [...prev, assistantMessage]);
    } catch (error) {
      console.error('Error querying:', error);
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: 'Sorry, I encountered an error while processing your query.',
      };
      setIsTyping(false);
      setMessages((prev) => [...prev, errorMessage]);
    }
  };

  return (
    <div className="flex h-screen w-full bg-background">
      <Sidebar
        documents={documents}
        onDeleteDocument={handleDeleteDocument}
        onClearAll={handleClearAll}
        onUploadDocument={handleUploadDocument}
        isCollapsed={sidebarCollapsed}
        onToggleCollapse={() => setSidebarCollapsed(!sidebarCollapsed)}
      />
      <ChatPanel 
        messages={messages} 
        onSendMessage={handleSendMessage} 
        isTyping={isTyping}
      />
    </div>
  );
}

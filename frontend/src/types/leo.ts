export interface Document {
  id: string;
  name: string;
  status: 'Indexed' | 'Processing' | 'Error';
}

export interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
}

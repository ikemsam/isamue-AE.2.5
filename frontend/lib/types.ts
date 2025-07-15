// Path: frontend/lib/types.ts
export interface Source {
  document: string;
  page: number;
}

export interface Message {
  id: string;
  text: string;
  sender: 'user' | 'bot';
  sources?: Source[];
  cost?: number; // Add optional cost
}
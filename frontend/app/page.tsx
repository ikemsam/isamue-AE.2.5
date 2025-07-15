// Path: frontend/app/page.tsx
'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '../context/AuthContext';
import { Message } from '../lib/types';
import ChatWindow from '../components/ChatWindow';
import InputBar from '../components/InputBar';

export default function ChatPage() {
  const { isAuthenticated, token, logout } = useAuth();
  const router = useRouter();
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    if (!isAuthenticated) {
      router.push('/login');
    } else {
        setMessages([
          {
            id: 'initial',
            text: "Hello! I'm your AI Career Consultant. How can I assist you today?",
            sender: 'bot',
          },
        ]);
    }
  }, [isAuthenticated, router]);

  const handleSendMessage = async (text: string) => {
    const userMessage: Message = { id: Date.now().toString(), text, sender: 'user' };
    
    const currentHistory = [...messages, userMessage].map(msg => ({
      role: msg.sender,
      content: msg.text
    }));

    setMessages(prev => [...prev, userMessage]);
    setIsLoading(true);

    try {
      const res = await fetch('http://localhost:8000/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify({ query: text, chat_history: currentHistory.slice(0, -1) }),
      });

      if (!res.ok) throw new Error(`API Error: ${res.statusText}`);

      const data = await res.json();
      const botMessage: Message = {
        id: (Date.now() + 1).toString(),
        text: data.answer || 'Sorry, I encountered an error.',
        sender: 'bot',
        sources: data.sources || [],
        cost: data.cost || 0,
      };
      setMessages(prev => [...prev, botMessage]);
    } catch (error) {
      console.error('Failed to fetch:', error);
      const errorMessage: Message = { id: (Date.now() + 1).toString(), text: 'Error connecting to the server.', sender: 'bot' };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  // --- THIS IS THE FIX ---
  const handleExport = () => {
    // Filter out any messages that might not be useful for export if needed
    const exportableMessages = messages.map(({ id, text, sender }) => ({ id, text, sender }));
    const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(exportableMessages, null, 2));
    const downloadAnchorNode = document.createElement('a');
    downloadAnchorNode.setAttribute("href", dataStr);
    downloadAnchorNode.setAttribute("download", "chat_history.json");
    document.body.appendChild(downloadAnchorNode);
    downloadAnchorNode.click();
    downloadAnchorNode.remove();
  };
  // --- END OF FIX ---

  if (!isAuthenticated) {
    return <div className="flex items-center justify-center min-h-screen text-white">Loading...</div>;
  }

  return (
    <main className="flex min-h-screen flex-col items-center justify-center p-4 sm:p-8">
      <div className="w-full max-w-4xl flex-1 flex flex-col">
        <header className='text-center my-6 flex justify-between items-center'>
            <button onClick={handleExport} className="bg-gray-600 hover:bg-gray-700 text-white text-sm font-bold py-2 px-4 rounded">Export Chat</button>
            <div>
                <h1 className="text-4xl font-bold text-white">Career Consultant Bot</h1>
                <p className='text-gray-400'>Personalized for you</p>
            </div>
            <button onClick={logout} className="bg-red-600 hover:bg-red-700 text-white text-sm font-bold py-2 px-4 rounded">Logout</button>
        </header>
        <ChatWindow messages={messages} isLoading={isLoading} />
        <InputBar onSendMessage={handleSendMessage} isLoading={isLoading} />
      </div>
    </main>
  );
}
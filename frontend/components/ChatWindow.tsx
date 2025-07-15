 import React, { useEffect, useRef } from 'react';
import { Message } from '../lib/types';
import ChatMessage from './ChatMessage';

interface Props {
  messages: Message[];
  isLoading: boolean;
}

const ChatWindow = ({ messages, isLoading }: Props) => {
  const messagesEndRef = useRef<null | HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(scrollToBottom, [messages, isLoading]);

  return (
    <div className="flex-1 overflow-y-auto p-4 bg-gray-800 rounded-lg mb-4 border border-gray-700">
      {messages.map((msg) => (
        <ChatMessage key={msg.id} message={msg} />
      ))}
      {isLoading && (
        <div className="flex justify-start">
            <div className="bg-gray-700 rounded-lg px-4 py-2 m-1 animate-pulse text-gray-400">
                Thinking...
            </div>
        </div>
      )}
      <div ref={messagesEndRef} />
    </div>
  );
};

export default ChatWindow;
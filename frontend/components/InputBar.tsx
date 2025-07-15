import React, { useState } from 'react';

interface Props {
  onSendMessage: (text: string) => void;
  isLoading: boolean;
}

const InputBar = ({ onSendMessage, isLoading }: Props) => {
  const [text, setText] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (text.trim() && !isLoading) {
      onSendMessage(text);
      setText('');
    }
  };

  return (
    <form onSubmit={handleSubmit} className="flex">
      <input
        type="text"
        value={text}
        onChange={(e) => setText(e.target.value)}
        placeholder="Ask about career trends, salaries, or skills..."
        className="flex-1 p-3 rounded-l-lg bg-gray-700 text-white border border-gray-600 focus:outline-none focus:ring-2 focus:ring-blue-500"
        disabled={isLoading}
      />
      <button
        type="submit"
        className="px-6 py-3 bg-blue-600 text-white font-semibold rounded-r-lg hover:bg-blue-700 disabled:bg-blue-800 disabled:cursor-not-allowed"
        disabled={isLoading}
      >
        Send
      </button>
    </form>
  );
};

export default InputBar;
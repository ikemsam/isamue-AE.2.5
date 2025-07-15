// Path: frontend/components/ChatMessage.tsx
import { Message } from '../lib/types';
import ReactMarkdown from 'react-markdown';

const ChatMessage = ({ message }: { message: Message }) => {
  const isUser = message.sender === 'user';
  
  const formatDocumentName = (docPath: string) => {
    try { return docPath.split(/[\\/]/).pop() || docPath; }
    catch (e) { return docPath; }
  };

  return (
    <div className={`flex my-2 ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div className={`max-w-2xl rounded-lg px-4 py-2 ${isUser ? 'bg-blue-600 text-white' : 'bg-gray-700 text-gray-200'}`}>
        <div className="prose prose-invert prose-p:my-2 prose-headings:my-3">
             <ReactMarkdown>{message.text}</ReactMarkdown>
        </div>
        {/* Render sources and cost if they exist */}
        {!isUser && (message.sources || message.cost) && (
          <div className="mt-4 border-t border-gray-500 pt-2">
            {message.sources && message.sources.length > 0 && (
              <div className="mb-2">
                <h4 className="text-xs font-bold text-gray-400 mb-1">Sources:</h4>
                <div className="flex flex-wrap gap-2">
                  {message.sources.map((source, index) => (
                    <div key={index} className="bg-gray-600 text-xs text-gray-300 rounded-full px-2 py-1">
                      {formatDocumentName(source.document)} (p. {source.page})
                    </div>
                  ))}
                </div>
              </div>
            )}
            {message.cost && message.cost > 0 && (
              <div>
                 <p className="text-xs text-gray-400">Cost: ${message.cost.toFixed(6)}</p>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default ChatMessage;
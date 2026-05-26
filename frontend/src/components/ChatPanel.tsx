import React, { useState, useRef, useEffect } from 'react';
import { Send, Upload } from 'lucide-react';
import { uploadCatalogue, sendChatMessage } from '../services/api';
import { Product } from '../types/product';

interface Props {
  onProductsLoaded: (products: Product[]) => void;
  onProductUpdate: (product: Product) => void;
  products: Product[];
}

interface Message {
    role: 'user' | 'bot';
    content: string;
}

const ChatPanel: React.FC<Props> = ({ onProductsLoaded, onProductUpdate, products }) => {
  const [messages, setMessages] = useState<Message[]>([
      { role: 'bot', content: 'Hello! Upload a catalogue (PDF, Image, or JSON) to get started.' }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
      const file = e.target.files?.[0];
      if (!file) return;

      setLoading(true);
      setMessages(prev => [...prev, { role: 'user', content: `Uploaded ${file.name}` }]);
      
      try {
          const res = await uploadCatalogue(file);
          onProductsLoaded(res.products);
          setMessages(prev => [...prev, { role: 'bot', content: `I found ${res.products.length} products. Let's iterate through them.` }]);
          
          // Initial trigger for chat to asking about the first product
           // We cheat a bit and send an empty message to trigger the bot's "next step" logic
           const chatRes = await sendChatMessage({ message: "" });
           setMessages(prev => [...prev, { role: 'bot', content: chatRes.response }]);

      } catch (err) {
          setMessages(prev => [...prev, { role: 'bot', content: 'Error uploading catalogue.' }]);
      } finally {
          setLoading(false);
      }
  };

  const handeSend = async () => {
      if (!input.trim()) return;
      const userText = input;
      setInput('');
      setMessages(prev => [...prev, { role: 'user', content: userText }]);
      setLoading(true);

      try {
          // Identify current active product (first incomplete)
          const activeProduct = products.find(p => p.status === 'incomplete');
          
          const res = await sendChatMessage({ 
              message: userText, 
              product_id: activeProduct?.id 
          });
          
          setMessages(prev => [...prev, { role: 'bot', content: res.response }]);
          if (res.product_update) {
              onProductUpdate(res.product_update);
          }
      } catch (e) {
          setMessages(prev => [...prev, { role: 'bot', content: "Sorry, I encountered an error." }]);
      } finally {
          setLoading(false);
      }
  };

  return (
    <div className="flex flex-col h-full bg-white border-r">
      <div className="p-4 border-b bg-indigo-600 text-white flex justify-between items-center">
          <h1 className="font-bold text-lg">Ind2B AI Agent</h1>
      </div>

      <div className="flex-1 overflow-y-auto p-4 space-y-4">
          {messages.map((m, i) => (
              <div key={i} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                  <div className={`max-w-[80%] rounded-lg px-4 py-2 text-sm shadow-sm ${m.role === 'user' ? 'bg-indigo-600 text-white' : 'bg-gray-100 text-gray-800'}`}>
                      {m.content}
                  </div>
              </div>
          ))}
          {loading && <div className="text-xs text-gray-400 italic ml-2">Thinking...</div>}
          <div ref={messagesEndRef} />
      </div>

      <div className="p-4 border-t bg-gray-50">
         <div className="flex gap-2">
             <button onClick={() => fileInputRef.current?.click()} className="p-2 text-gray-500 hover:text-indigo-600 transition-colors">
                 <Upload size={20} />
             </button>
             <input type="file" hidden ref={fileInputRef} onChange={handleUpload} accept=".json,.txt,.pdf,.png,.jpg" />
             
             <input 
                value={input}
                onChange={e => setInput(e.target.value)}
                onKeyDown={e => e.key === 'Enter' && handeSend()}
                placeholder="Type your reply..."
                className="flex-1 border rounded-md px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
             />
             <button onClick={handeSend} disabled={loading} className="bg-indigo-600 text-white p-2 rounded-md hover:bg-indigo-700 transition-colors disabled:opacity-50">
                 <Send size={20} />
             </button>
         </div>
      </div>
    </div>
  );
};

export default ChatPanel;

import { useState, useEffect, useRef } from 'react';
import Header from './components/Header';
import ChatArea from './components/ChatArea';
import ChatInput from './components/ChatInput';
import TicketsPanel from './components/TicketsPanel';
import { sendMessage, getChatHistory, getHealth, getReady } from './lib/api';

function App() {
  const [sessionId] = useState(() => {
    const stored = localStorage.getItem('chat_session_id');
    return stored || crypto.randomUUID();
  });
  const [messages, setMessages] = useState<{ role: 'user' | 'assistant'; content: string; timestamp?: string }[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [apiStatus, setApiStatus] = useState<'online' | 'offline'>('offline');
  const [showTickets, setShowTickets] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    localStorage.setItem('chat_session_id', sessionId);
  }, [sessionId]);

  useEffect(() => {
    const checkHealth = async () => {
      try {
        const health = await getHealth();
        setApiStatus(health.status === 'ok' ? 'online' : 'offline');
      } catch {
        setApiStatus('offline');
      }
    };

    checkHealth();
    const interval = setInterval(checkHealth, 30000);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    const loadHistory = async () => {
      try {
        const history = await getChatHistory(sessionId);
        if (history.messages && history.messages.length > 0) {
          setMessages(history.messages.map((m: { role: string; content: string }) => ({
            role: m.role as 'user' | 'assistant',
            content: m.content,
          })));
        }
      } catch (err) {
        console.error('Failed to load history:', err);
      }
    };

    loadHistory();
  }, [sessionId]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSendMessage = async (content: string) => {
    setIsLoading(true);
    setError(null);

    // Add user message immediately
    setMessages(prev => [...prev, { role: 'user', content }]);

    try {
      const response = await sendMessage(sessionId, content);
      setMessages(prev => [...prev, { role: 'assistant', content: response.response }]);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to send message');
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: 'Sorry, I encountered an error. Please try again.'
      }]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-bg-primary flex flex-col">
      <Header
        apiStatus={apiStatus}
        onTicketsClick={() => setShowTickets(!showTickets)}
        showTickets={showTickets}
      />

      <main className="flex-1 max-w-6xl w-full mx-auto p-4 md:p-8 flex gap-8">
        <div className="flex-1 flex flex-col">
          <ChatArea
            messages={messages}
            isLoading={isLoading}
            error={error}
            messagesEndRef={messagesEndRef}
          />

          <ChatInput onSend={handleSendMessage} isLoading={isLoading} />
        </div>

        {showTickets && (
          <TicketsPanel onClose={() => setShowTickets(false)} />
        )}
      </main>
    </div>
  );
}

export default App;
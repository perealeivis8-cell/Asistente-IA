import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';

const Chat = () => {
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [loading, setLoading] = useState(false);
  const [sessionId, setSessionId] = useState(null);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  useEffect(() => { scrollToBottom(); }, [messages]);
  useEffect(() => { initChat(); }, []);

  const initChat = async () => {
    try {
      setLoading(true);
      const res = await axios.post('http://localhost:8000/chat', { message: 'iniciar chat' });
      if (res.data.session_id) setSessionId(res.data.session_id);
      setMessages([{ text: '¡Hola! Soy tu asistente. ¿Cuál es tu nombre?', sender: 'bot' }]);
    } catch {
      setMessages([{ text: 'Lo siento, tuve problemas para conectarme. Intenta de nuevo.', sender: 'bot' }]);
    } finally { setLoading(false); }
  };

  const sendMessage = async (message) => {
    if (!message.trim()) return;
    try {
      setLoading(true);
      setMessages(prev => [...prev, { text: message, sender: 'user' }]);
      const payload = { message };
      if (sessionId) payload.session_id = sessionId;
      const res = await axios.post('http://localhost:8000/chat', payload);
      if (res.data.session_id) setSessionId(res.data.session_id);
      setMessages(prev => [...prev, { text: res.data.response || 'Recibí tu mensaje', sender: 'bot' }]);
      setInputMessage('');
    } catch {
      setMessages(prev => [...prev, { text: 'No pude procesar tu mensaje. Intenta de nuevo.', sender: 'bot' }]);
    } finally { setLoading(false); }
  };

  const handleSubmit = (e) => { e.preventDefault(); sendMessage(inputMessage); };
  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendMessage(inputMessage); }
  };

  const now = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

  const BotIcon = () => (
    <svg fill="none" viewBox="0 0 24 24">
      <path strokeLinecap="round" strokeLinejoin="round"
        d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
    </svg>
  );

  return (
    <div className="chat-shell">
      <div className="chat-panel">
        <div className="chat-header">
          <div className="chat-header-left">
            <div className="chat-avatar">
              <BotIcon />
              <div className="chat-avatar-online" />
            </div>
            <div>
              <div className="chat-name">Asistente Vanessa</div>
              <div className="chat-sub">
                <div className="online-dot" />
                En línea · Respondo en segundos
              </div>
            </div>
          </div>
          <div className="chat-pill">
            <div className="online-dot" />
            Activo
          </div>
        </div>

        <div className="chat-body">
          {messages.map((msg, i) => (
            <div key={i} className={`msg-row ${msg.sender}`}>
              <div className={`msg-icon ${msg.sender}`}>
                {msg.sender === 'bot' ? <BotIcon /> : 'Tú'}
              </div>
              <div className="msg-col">
                <div className={`msg-bubble ${msg.sender}`}>{msg.text}</div>
                <div className="msg-time">{now}</div>
              </div>
            </div>
          ))}

          {loading && (
            <div className="msg-row bot">
              <div className="msg-icon bot"><BotIcon /></div>
              <div className="msg-col">
                <div className="msg-bubble bot">
                  <div className="typing-dots"><span /><span /><span /></div>
                </div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <div className="chat-input-area">
          <form onSubmit={handleSubmit}>
            <div className="chat-input-box">
              <input
                type="text"
                value={inputMessage}
                onChange={e => setInputMessage(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Escribe tu mensaje..."
                disabled={loading}
                className="chat-input"
              />
              <button
                type="submit"
                disabled={loading || !inputMessage.trim()}
                className="send-btn"
                aria-label="Enviar mensaje"
              >
                <svg
                  width="18"
                  height="18"
                  viewBox="0 0 24 24"
                  fill="none"
                >
                  <path
                    d="M12 19V5M5 12L12 5L19 12"
                    stroke="#60a5fa"
                    strokeWidth="3"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                  />
                </svg>
              </button>
            </div>
          </form>
        </div>

      </div>
    </div>
  );
};

export default Chat;
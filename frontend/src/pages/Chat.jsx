import React, { useState, useRef, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Send, Bot, User } from 'lucide-react';
import api from '../api';
import './Chat.css';

export default function Chat() {
  const [messages, setMessages] = useState([
    { role: 'assistant', content: 'Hi there! I am your AI study assistant. How can I help you today?' }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [suggestions, setSuggestions] = useState([]);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  const handleSend = async (text = input) => {
    if (!text.trim()) return;
    
    const newMsg = { role: 'user', content: text };
    const newHistory = [...messages, newMsg];
    setMessages(newHistory);
    setInput('');
    setSuggestions([]);
    setLoading(true);

    try {
      // Get plan context if available
      let planId = null;
      let syllabusId = null;
      try {
        const pRes = await api.get('/plan/list');
        if (pRes.data.length > 0) {
          planId = pRes.data[0].id;
          syllabusId = pRes.data[0].syllabus_id;
        }
      } catch (e) {}

      const res = await api.post('/chat', {
        message: text,
        history: messages,
        plan_id: planId,
        syllabus_id: syllabusId
      });

      setMessages([...newHistory, { role: 'assistant', content: res.data.message }]);
      if (res.data.suggestions) {
        setSuggestions(res.data.suggestions);
      }
    } catch (err) {
      console.error(err);
      setMessages([...newHistory, { role: 'assistant', content: 'Sorry, I encountered an error.' }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="chat-container glass-panel">
      <div className="chat-header">
        <h2><Bot size={24} className="text-primary" /> Study Assistant</h2>
      </div>

      <div className="chat-messages">
        {messages.map((msg, idx) => (
          <motion.div 
            key={idx}
            className={`message-wrapper ${msg.role}`}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
          >
            <div className="avatar">
              {msg.role === 'assistant' ? <Bot size={20} /> : <User size={20} />}
            </div>
            <div className="message-content">
              {msg.content}
            </div>
          </motion.div>
        ))}
        {loading && (
          <div className="message-wrapper assistant">
            <div className="avatar"><Bot size={20} /></div>
            <div className="message-content typing-indicator">
              <span></span><span></span><span></span>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {suggestions.length > 0 && !loading && (
        <div className="suggestions-bar">
          {suggestions.map((sugg, idx) => (
            <button 
              key={idx} 
              className="sugg-btn"
              onClick={() => handleSend(sugg)}
            >
              {sugg}
            </button>
          ))}
        </div>
      )}

      <div className="chat-input-area">
        <input 
          type="text"
          className="input-field chat-input"
          placeholder="Ask a study question..."
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && handleSend()}
        />
        <button 
          className="btn btn-primary send-btn"
          onClick={() => handleSend()}
          disabled={loading || !input.trim()}
        >
          <Send size={18} />
        </button>
      </div>
    </div>
  );
}

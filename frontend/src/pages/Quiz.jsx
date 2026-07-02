import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Brain, ArrowRight, CheckCircle2, XCircle } from 'lucide-react';
import api from '../api';
import './Quiz.css';

export default function Quiz() {
  const [setup, setSetup] = useState(true);
  const [loading, setLoading] = useState(false);
  const [quiz, setQuiz] = useState(null);
  const [topic, setTopic] = useState('');
  const [difficulty, setDifficulty] = useState(3);
  
  const [answers, setAnswers] = useState({});
  const [evaluating, setEvaluating] = useState(false);
  const [results, setResults] = useState(null);

  const handleGenerate = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const res = await api.post('/quiz/generate', {
        topic,
        difficulty,
        num_questions: 5
      });
      setQuiz(res.data);
      setSetup(false);
    } catch (err) {
      console.error(err);
      alert('Failed to generate quiz');
    } finally {
      setLoading(false);
    }
  };

  const handleAnswerSelect = (qId, answer) => {
    setAnswers({ ...answers, [qId]: answer });
  };

  const handleSubmitQuiz = async () => {
    setEvaluating(true);
    try {
      const formattedAnswers = Object.entries(answers).map(([qId, ans]) => ({
        question_id: parseInt(qId),
        user_answer: ans
      }));

      const res = await api.post('/quiz/evaluate', {
        quiz_id: quiz.id,
        answers: formattedAnswers
      });
      setResults(res.data);
    } catch (err) {
      console.error(err);
      alert('Failed to evaluate quiz');
    } finally {
      setEvaluating(false);
    }
  };

  return (
    <div className="quiz-container">
      <div className="page-header">
        <h1>AI Practice Quiz</h1>
        <p className="text-muted">Test your knowledge on any topic.</p>
      </div>

      <AnimatePresence mode="wait">
        {setup && (
          <motion.div 
            key="setup"
            className="glass-panel quiz-setup"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
          >
            <form onSubmit={handleGenerate} className="flex-col gap-4">
              <div className="input-group">
                <label className="label">What do you want to practice?</label>
                <input 
                  required
                  className="input-field" 
                  placeholder="e.g. Backpropagation in Neural Networks"
                  value={topic}
                  onChange={e => setTopic(e.target.value)}
                />
              </div>
              <div className="input-group">
                <label className="label">Difficulty (1 = Easy, 5 = Hard)</label>
                <input 
                  type="range" 
                  min="1" max="5" 
                  className="range-slider"
                  value={difficulty}
                  onChange={e => setDifficulty(parseInt(e.target.value))}
                />
                <div className="text-center mt-2 font-bold text-primary">{difficulty}</div>
              </div>
              <button className="btn btn-primary btn-lg mt-4" type="submit" disabled={loading}>
                {loading ? 'Generating...' : (
                  <><Brain size={20} /> Generate Quiz</>
                )}
              </button>
            </form>
          </motion.div>
        )}

        {!setup && quiz && !results && (
          <motion.div 
            key="quiz"
            className="quiz-active"
            initial={{ opacity: 0, x: 50 }}
            animate={{ opacity: 1, x: 0 }}
          >
            <div className="questions-list">
              {quiz.questions.map((q, idx) => (
                <div key={q.id} className="glass-panel question-card">
                  <h3><span className="q-num">Q{idx + 1}</span> {q.question}</h3>
                  
                  {q.type === 'mcq' ? (
                    <div className="options-grid">
                      {q.options.map(opt => (
                        <button
                          key={opt.label}
                          className={`option-btn ${answers[q.id] === opt.label ? 'selected' : ''}`}
                          onClick={() => handleAnswerSelect(q.id, opt.label)}
                        >
                          <span className="opt-label">{opt.label}</span>
                          <span className="opt-text">{opt.text}</span>
                        </button>
                      ))}
                    </div>
                  ) : (
                    <textarea 
                      className="input-field mt-4"
                      rows="4"
                      placeholder="Type your answer here..."
                      value={answers[q.id] || ''}
                      onChange={e => handleAnswerSelect(q.id, e.target.value)}
                    />
                  )}
                </div>
              ))}
            </div>

            <button 
              className="btn btn-primary btn-lg w-full mt-4 submit-quiz-btn"
              onClick={handleSubmitQuiz}
              disabled={evaluating || Object.keys(answers).length < quiz.questions.length}
            >
              {evaluating ? 'Evaluating...' : 'Submit Answers'}
            </button>
          </motion.div>
        )}

        {results && (
          <motion.div 
            key="results"
            className="quiz-results"
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
          >
            <div className="glass-panel results-header text-center">
              <h2>Quiz Results</h2>
              <div className="score-display">
                <span className="score-big">{results.percentage}%</span>
                <span className="score-small">{results.score} / {results.total} correct</span>
              </div>
              <p className="feedback-text">{results.feedback}</p>
              <button className="btn btn-secondary mt-4" onClick={() => { setSetup(true); setResults(null); setQuiz(null); setAnswers({}); }}>
                Take Another Quiz
              </button>
            </div>

            <div className="results-list mt-4">
              {results.results.map((r, idx) => (
                <div key={r.question_id} className={`glass-panel result-card ${r.is_correct ? 'correct-bg' : 'incorrect-bg'}`}>
                  <div className="result-header">
                    <h3>Q{idx + 1}: {r.question}</h3>
                    {r.is_correct ? <CheckCircle2 className="text-success" size={24} /> : <XCircle className="text-danger" size={24} />}
                  </div>
                  
                  <div className="result-answers mt-4">
                    <div className="answer-block user-answer">
                      <span className="label">Your Answer:</span>
                      <p>{r.user_answer}</p>
                    </div>
                    {!r.is_correct && (
                      <div className="answer-block correct-answer">
                        <span className="label">Correct Answer:</span>
                        <p>{r.correct_answer}</p>
                      </div>
                    )}
                  </div>
                  
                  <div className="explanation mt-4">
                    <span className="label">Explanation:</span>
                    <p>{r.explanation}</p>
                  </div>
                </div>
              ))}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

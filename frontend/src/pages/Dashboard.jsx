import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { CheckCircle2, Clock, Calendar as CalendarIcon, AlertCircle } from 'lucide-react';
import api from '../api';
import MotivationScore from '../components/MotivationScore';
import './Dashboard.css';

export default function Dashboard() {
  const [plans, setPlans] = useState([]);
  const [activePlan, setActivePlan] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchPlans();
  }, []);

  const fetchPlans = async () => {
    try {
      const res = await api.get('/plan/list');
      setPlans(res.data);
      if (res.data.length > 0) {
        setActivePlan(res.data[0]);
      }
    } catch (err) {
      console.error('Failed to fetch plans', err);
    } finally {
      setLoading(false);
    }
  };

  const getTodayTasks = () => {
    if (!activePlan) return null;
    const todayStr = new Date().toISOString().split('T')[0];
    const todayPlan = activePlan.days.find(d => d.date.startsWith(todayStr));
    return todayPlan;
  };

  if (loading) {
    return <div className="loading-state">Loading dashboard...</div>;
  }

  if (!activePlan) {
    return (
      <div className="empty-state glass-panel">
        <h2>Welcome to StudyAI</h2>
        <p>You don't have any active study plans yet.</p>
        <button className="btn btn-primary mt-4" onClick={() => window.location.href='/syllabus'}>
          Create a Study Plan
        </button>
      </div>
    );
  }

  const todayPlan = getTodayTasks();
  const examDate = new Date(activePlan.exam_date);
  const daysLeft = Math.ceil((examDate - new Date()) / (1000 * 60 * 60 * 24));

  return (
    <div className="dashboard-container">
      <header className="dashboard-header">
        <div>
          <h1>Dashboard</h1>
          <p className="text-muted">Tracking progress for {activePlan.subject_name}</p>
        </div>
        <div className="exam-countdown glass-panel">
          <CalendarIcon size={20} className="text-primary" />
          <div>
            <span className="countdown-number">{daysLeft > 0 ? daysLeft : 0}</span>
            <span className="countdown-label">Days to Exam</span>
          </div>
        </div>
      </header>

      <div className="dashboard-grid">
        {/* Left Column: Today's Tasks */}
        <div className="dashboard-main">
          <div className="glass-panel tasks-panel">
            <h2 className="panel-title">Today's Study Plan</h2>
            
            {!todayPlan ? (
              <div className="info-alert">No tasks scheduled for today. Check your full plan!</div>
            ) : todayPlan.is_rest_day ? (
              <div className="success-alert">
                <CheckCircle2 size={20} />
                <p>Today is a scheduled rest day. Take a break and recharge!</p>
              </div>
            ) : (
              <div className="tasks-list">
                {todayPlan.tasks.map((task, idx) => (
                  <motion.div 
                    key={idx}
                    className={`task-item ${task.completed ? 'completed' : ''}`}
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: idx * 0.1 }}
                  >
                    <div className="task-info">
                      <h3>{task.topic}</h3>
                      {task.subtopic && <p className="subtopic">{task.subtopic}</p>}
                    </div>
                    <div className="task-meta">
                      <span className="task-hours"><Clock size={14} /> {task.hours}h</span>
                      {task.completed ? (
                        <span className="status-badge success">Completed</span>
                      ) : (
                        <span className="status-badge pending">Pending</span>
                      )}
                    </div>
                  </motion.div>
                ))}
              </div>
            )}
            
            <div className="mt-4 flex gap-4">
              <button className="btn btn-primary" onClick={() => window.location.href='/plan'}>
                View Full Calendar
              </button>
            </div>
          </div>
        </div>

        {/* Right Column: Motivation & Quick Stats */}
        <div className="dashboard-sidebar">
          <div className="glass-panel score-panel">
            <h2 className="panel-title">AI Motivation Score</h2>
            <MotivationScore 
              score={activePlan.motivation_score} 
              message={activePlan.motivation_message} 
            />
          </div>

          <div className="glass-panel stats-panel mt-4">
            <h2 className="panel-title">Quick Actions</h2>
            <div className="action-buttons">
              <button className="btn btn-secondary w-full" onClick={() => window.location.href='/quiz'}>
                Take a Practice Quiz
              </button>
              <button className="btn btn-secondary w-full" onClick={() => window.location.href='/chat'}>
                Ask AI Assistant
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

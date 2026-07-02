import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { CheckCircle2, Circle, AlertCircle, Clock, RotateCcw } from 'lucide-react';
import api from '../api';
import './StudyPlan.css';

export default function StudyPlan() {
  const [plan, setPlan] = useState(null);
  const [loading, setLoading] = useState(true);
  const [rescheduling, setRescheduling] = useState(false);

  useEffect(() => {
    fetchPlan();
  }, []);

  const fetchPlan = async () => {
    try {
      const res = await api.get('/plan/list');
      if (res.data.length > 0) {
        setPlan(res.data[0]);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleCompleteTask = async (dateStr, topic, subtopic) => {
    try {
      await api.post('/progress/complete', {
        plan_id: plan.id,
        date: dateStr,
        topic,
        subtopic
      });
      fetchPlan(); // Refresh plan
    } catch (err) {
      console.error(err);
    }
  };

  const handleSkipDay = async (dateStr) => {
    try {
      await api.post('/progress/skip', {
        plan_id: plan.id,
        date: dateStr
      });
      fetchPlan();
    } catch (err) {
      console.error(err);
    }
  };

  const handleReschedule = async () => {
    setRescheduling(true);
    try {
      await api.post(`/plan/${plan.id}/reschedule`, { plan_id: plan.id });
      await fetchPlan();
    } catch (err) {
      console.error(err);
      alert('Rescheduling failed. Make sure you have skipped days to reschedule.');
    } finally {
      setRescheduling(false);
    }
  };

  if (loading) return <div>Loading...</div>;
  if (!plan) return <div>No active plan found. Please create one.</div>;

  const today = new Date().toISOString().split('T')[0];

  return (
    <div className="study-plan-container">
      <div className="plan-header">
        <div>
          <h1>Study Plan</h1>
          <p className="text-muted">{plan.subject_name}</p>
        </div>
        <button 
          className="btn btn-secondary"
          onClick={handleReschedule}
          disabled={rescheduling}
        >
          <RotateCcw size={16} />
          {rescheduling ? 'Rescheduling...' : 'Reschedule Skipped Days'}
        </button>
      </div>

      <div className="timeline">
        {plan.days.map((day, idx) => {
          const isToday = day.date === today;
          const isPast = day.date < today;
          let statusClass = '';
          if (day.skipped) statusClass = 'skipped';
          else if (day.completed) statusClass = 'completed';
          else if (isPast && !day.completed) statusClass = 'missed';
          else if (isToday) statusClass = 'today';

          const dateObj = new Date(day.date);
          const dateStrFormatted = dateObj.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' });

          return (
            <motion.div 
              key={idx}
              className={`timeline-item ${statusClass}`}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: idx * 0.05 }}
            >
              <div className="timeline-date">
                <span className="date-month">{dateObj.toLocaleDateString('en-US', { month: 'short' })}</span>
                <span className="date-day">{dateObj.getDate()}</span>
                <span className="date-weekday">{dateObj.toLocaleDateString('en-US', { weekday: 'short' })}</span>
              </div>
              
              <div className="timeline-content glass-panel">
                <div className="day-header">
                  <h3>{isToday ? 'Today' : dateStrFormatted}</h3>
                  <div className="day-badges">
                    {day.is_rest_day && <span className="badge info">Rest Day</span>}
                    {day.is_revision_day && <span className="badge warning">Revision</span>}
                    {day.skipped && <span className="badge danger">Skipped</span>}
                    {isPast && !day.completed && !day.skipped && !day.is_rest_day && <span className="badge danger">Missed</span>}
                  </div>
                </div>

                {!day.is_rest_day && (
                  <div className="day-tasks">
                    {day.tasks.map((task, tIdx) => (
                      <div key={tIdx} className={`task-row ${task.completed ? 'task-done' : ''}`}>
                        <button 
                          className="task-check"
                          onClick={() => handleCompleteTask(day.date, task.topic, task.subtopic)}
                          disabled={task.completed || day.skipped}
                        >
                          {task.completed ? <CheckCircle2 className="text-success" /> : <Circle />}
                        </button>
                        <div className="task-details">
                          <span className="task-topic">{task.topic}</span>
                          {task.subtopic && <span className="task-subtopic">{task.subtopic}</span>}
                        </div>
                        <span className="task-time"><Clock size={14}/> {task.hours}h</span>
                      </div>
                    ))}
                    
                    {(!day.completed && !day.skipped && !isPast && !isToday) && (
                      <button 
                        className="btn-skip-day text-btn"
                        onClick={() => handleSkipDay(day.date)}
                      >
                        Skip this day
                      </button>
                    )}
                  </div>
                )}
              </div>
            </motion.div>
          );
        })}
      </div>
    </div>
  );
}

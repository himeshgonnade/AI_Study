import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import api from '../api';
import './Progress.css';

export default function Progress() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchProgress();
  }, []);

  const fetchProgress = async () => {
    try {
      const plansRes = await api.get('/plan/list');
      if (plansRes.data.length > 0) {
        const planId = plansRes.data[0].id;
        const progRes = await api.get(`/progress/${planId}`);
        setStats(progRes.data);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div>Loading progress...</div>;
  if (!stats) return <div>No plan active to show progress.</div>;

  return (
    <div className="progress-container">
      <div className="page-header">
        <h1>Progress Analytics</h1>
      </div>

      <div className="stats-grid">
        <StatCard title="Overall Completion" value={`${stats.overall_percentage}%`} />
        <StatCard title="Tasks Completed" value={`${stats.completed_tasks} / ${stats.total_tasks}`} />
        <StatCard title="Hours Studied" value={`${stats.completed_hours}h / ${stats.total_hours}h`} />
        <StatCard title="Days to Exam" value={stats.days_remaining} isWarning={stats.days_remaining < 7} />
      </div>

      <div className="glass-panel mt-4">
        <h2 className="mb-4">Topic Completion</h2>
        <div className="chart-container" style={{ height: 300 }}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={stats.topics} layout="vertical" margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
              <XAxis type="number" domain={[0, 100]} hide />
              <YAxis dataKey="topic" type="category" width={150} tick={{fill: '#94a3b8'}} />
              <Tooltip 
                contentStyle={{ backgroundColor: '#1e293b', border: 'none', borderRadius: '8px', color: 'white' }}
                cursor={{ fill: 'rgba(255,255,255,0.05)' }}
                formatter={(value) => [`${value}%`, 'Completed']}
              />
              <Bar dataKey="percentage" radius={[0, 4, 4, 0]}>
                {stats.topics.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.percentage === 100 ? '#10b981' : '#8b5cf6'} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="glass-panel mt-4">
        <h2 className="mb-4">Detailed Breakdown</h2>
        <div className="table-wrapper">
          <table className="progress-table">
            <thead>
              <tr>
                <th>Topic</th>
                <th>Tasks</th>
                <th>Hours</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {stats.topics.map((topic, idx) => (
                <tr key={idx}>
                  <td>{topic.topic}</td>
                  <td>{topic.completed} / {topic.total}</td>
                  <td>{topic.hours_done}h / {topic.hours_total}h</td>
                  <td>
                    <div className="progress-bar-bg">
                      <motion.div 
                        className="progress-bar-fill"
                        initial={{ width: 0 }}
                        animate={{ width: `${topic.percentage}%` }}
                        transition={{ duration: 1, delay: idx * 0.1 }}
                        style={{ backgroundColor: topic.percentage === 100 ? 'var(--success)' : 'var(--primary)' }}
                      />
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

function StatCard({ title, value, isWarning }) {
  return (
    <motion.div 
      className="glass-panel stat-card"
      initial={{ scale: 0.9, opacity: 0 }}
      animate={{ scale: 1, opacity: 1 }}
    >
      <h3>{title}</h3>
      <div className={`stat-value ${isWarning ? 'text-warning' : ''}`}>{value}</div>
    </motion.div>
  );
}

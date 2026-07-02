import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { TrendingUp, TrendingDown, AlertTriangle } from 'lucide-react';
import './MotivationScore.css';

export default function MotivationScore({ score, message }) {
  const [displayScore, setDisplayScore] = useState(0);

  useEffect(() => {
    // Animate score from 0 to actual score
    const duration = 1500;
    const steps = 60;
    const stepTime = duration / steps;
    const increment = score / steps;
    let current = 0;

    const timer = setInterval(() => {
      current += increment;
      if (current >= score) {
        setDisplayScore(score);
        clearInterval(timer);
      } else {
        setDisplayScore(current);
      }
    }, stepTime);

    return () => clearInterval(timer);
  }, [score]);

  // Determine color based on score
  let colorClass = 'text-success';
  let Icon = TrendingUp;
  if (score < 50) {
    colorClass = 'text-warning';
    Icon = TrendingDown;
  }
  if (score < 30) {
    colorClass = 'text-danger';
    Icon = AlertTriangle;
  }

  // Calculate circle stroke dasharray for the gauge
  const radius = 60;
  const circumference = 2 * Math.PI * radius;
  const strokeDashoffset = circumference - (displayScore / 100) * circumference;

  return (
    <div className="motivation-container">
      <div className="score-gauge-wrapper">
        <svg width="160" height="160" viewBox="0 0 160 160" className="score-svg">
          {/* Background circle */}
          <circle
            cx="80"
            cy="80"
            r={radius}
            fill="transparent"
            stroke="rgba(255, 255, 255, 0.1)"
            strokeWidth="12"
          />
          {/* Progress circle */}
          <circle
            cx="80"
            cy="80"
            r={radius}
            fill="transparent"
            stroke="currentColor"
            strokeWidth="12"
            strokeDasharray={circumference}
            strokeDashoffset={strokeDashoffset}
            strokeLinecap="round"
            className={`gauge-progress ${colorClass}`}
            transform="rotate(-90 80 80)"
          />
        </svg>
        <div className="score-content">
          <motion.span 
            className={`score-value ${colorClass}`}
            initial={{ scale: 0.5, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            transition={{ type: "spring", delay: 0.5 }}
          >
            {Math.round(displayScore)}%
          </motion.span>
        </div>
      </div>
      
      <motion.div 
        className="score-message-box"
        initial={{ y: 20, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ delay: 1 }}
      >
        <Icon className={`message-icon ${colorClass}`} size={24} />
        <p className="score-message">{message}</p>
      </motion.div>
    </div>
  );
}

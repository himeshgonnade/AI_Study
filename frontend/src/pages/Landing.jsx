import React from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Sparkles, BrainCircuit, Target, Zap } from 'lucide-react';
import './Landing.css';

export default function Landing() {
  const navigate = useNavigate();

  return (
    <div className="landing-container">
      <motion.div 
        className="hero-section"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8 }}
      >
        <h1 className="hero-title">
          Master Your Studies with <span className="text-gradient">AI</span>
        </h1>
        <p className="hero-subtitle">
          Upload your syllabus, set your exam date, and let our AI create the perfect, adaptive study plan for you.
        </p>
        
        <div className="cta-container">
          <button 
            className="btn btn-primary btn-lg"
            onClick={() => navigate('/syllabus')}
          >
            <Sparkles size={20} />
            Create Your Study Plan
          </button>
          <button 
            className="btn btn-secondary btn-lg"
            onClick={() => navigate('/dashboard')}
          >
            Go to Dashboard
          </button>
        </div>
      </motion.div>

      <div className="features-grid">
        <FeatureCard 
          icon={<BrainCircuit className="feature-icon" />}
          title="Adaptive Scheduling"
          description="Missed a day? No problem. The AI recalculates your optimal path to success."
          delay={0.2}
        />
        <FeatureCard 
          icon={<Target className="feature-icon" />}
          title="Motivation Score"
          description="Real-time predictive score showing your exact probability of finishing on time."
          delay={0.4}
        />
        <FeatureCard 
          icon={<Zap className="feature-icon" />}
          title="Instant Quizzes"
          description="Test your knowledge with AI-generated quizzes for any topic in your syllabus."
          delay={0.6}
        />
      </div>
    </div>
  );
}

function FeatureCard({ icon, title, description, delay }) {
  return (
    <motion.div 
      className="feature-card glass-panel"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.6, delay }}
      whileHover={{ y: -5 }}
    >
      <div className="feature-icon-wrapper">
        {icon}
      </div>
      <h3>{title}</h3>
      <p>{description}</p>
    </motion.div>
  );
}

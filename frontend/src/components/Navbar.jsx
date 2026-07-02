import React from 'react';
import { NavLink, useLocation } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Home, Calendar, LayoutDashboard, Target, MessageSquare, BookOpen } from 'lucide-react';
import './Navbar.css';

const navItems = [
  { path: '/', name: 'Home', icon: Home },
  { path: '/dashboard', name: 'Dashboard', icon: LayoutDashboard },
  { path: '/syllabus', name: 'Syllabus', icon: BookOpen },
  { path: '/plan', name: 'Study Plan', icon: Calendar },
  { path: '/progress', name: 'Progress', icon: Target },
  { path: '/chat', name: 'AI Chat', icon: MessageSquare },
];

export default function Navbar() {
  const location = useLocation();

  return (
    <nav className="sidebar glass-panel">
      <div className="logo-container">
        <div className="logo-icon">✨</div>
        <h2 className="logo-text">StudyAI</h2>
      </div>
      
      <div className="nav-links">
        {navItems.map((item) => {
          const isActive = location.pathname === item.path;
          const Icon = item.icon;
          
          return (
            <NavLink
              key={item.path}
              to={item.path}
              className={`nav-item ${isActive ? 'active' : ''}`}
            >
              {isActive && (
                <motion.div
                  layoutId="nav-pill"
                  className="active-pill"
                  transition={{ type: "spring", stiffness: 300, damping: 30 }}
                />
              )}
              <Icon className="nav-icon" size={20} />
              <span className="nav-text">{item.name}</span>
            </NavLink>
          );
        })}
      </div>
    </nav>
  );
}

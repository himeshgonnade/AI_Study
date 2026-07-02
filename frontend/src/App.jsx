import React from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar';
import Landing from './pages/Landing';
import Dashboard from './pages/Dashboard';
import SyllabusInput from './pages/SyllabusInput';
import StudyPlan from './pages/StudyPlan';
import Progress from './pages/Progress';
import Quiz from './pages/Quiz';
import Chat from './pages/Chat';
import './index.css';

function App() {
  return (
    <BrowserRouter>
      <div className="app-layout">
        <Navbar />
        <main className="main-content">
          <Routes>
            <Route path="/" element={<Landing />} />
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/syllabus" element={<SyllabusInput />} />
            <Route path="/plan" element={<StudyPlan />} />
            <Route path="/progress" element={<Progress />} />
            <Route path="/quiz" element={<Quiz />} />
            <Route path="/chat" element={<Chat />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}

export default App;

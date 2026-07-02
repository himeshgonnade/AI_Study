import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Plus, Trash2, Calendar, BookOpen, Clock, Upload, FileText } from 'lucide-react';
import api from '../api';
import './SyllabusInput.css';

export default function SyllabusInput() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [uploadingDoc, setUploadingDoc] = useState(false);
  const [recentDocs, setRecentDocs] = useState([]);
  const [formData, setFormData] = useState({
    subject_name: '',
    exam_date: '',
    daily_study_hours: 4.0,
    topics: [{ name: '', estimated_hours: 2.0, difficulty: 3, priority: 3, subtopics: [] }],
    document_id: null
  });

  useEffect(() => {
    api.get('/documents').then(res => setRecentDocs(res.data)).catch(console.error);
  }, []);

  const handleFileUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    
    setUploadingDoc(true);
    const form = new FormData();
    form.append('file', file);
    
    try {
      const res = await api.post('/documents/upload', form, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      setFormData(prev => ({
        ...prev,
        subject_name: res.data.subject_name || prev.subject_name,
        topics: res.data.topics && res.data.topics.length > 0 ? res.data.topics : prev.topics,
        document_id: res.data.id
      }));
      api.get('/documents').then(r => setRecentDocs(r.data)).catch(console.error);
    } catch (err) {
      console.error(err);
      const msg = err.response?.data?.detail || err.message;
      alert(`Failed to upload document: ${msg}`);
    } finally {
      setUploadingDoc(false);
    }
  };

  const handleSelectRecentDoc = (doc) => {
    setFormData(prev => ({
      ...prev,
      subject_name: doc.subject_name || prev.subject_name,
      topics: doc.topics && doc.topics.length > 0 ? doc.topics : prev.topics,
      document_id: doc.id
    }));
  };

  const handleAddTopic = () => {
    setFormData({
      ...formData,
      topics: [...formData.topics, { name: '', estimated_hours: 2.0, difficulty: 3, priority: 3, subtopics: [] }]
    });
  };

  const handleRemoveTopic = (index) => {
    const newTopics = formData.topics.filter((_, i) => i !== index);
    setFormData({ ...formData, topics: newTopics });
  };

  const handleTopicChange = (index, field, value) => {
    const newTopics = [...formData.topics];
    newTopics[index][field] = value;
    setFormData({ ...formData, topics: newTopics });
  };

  const handleAddSubtopic = (topicIndex) => {
    const newTopics = [...formData.topics];
    newTopics[topicIndex].subtopics.push({ name: '', estimated_hours: 1.0, difficulty: 3 });
    setFormData({ ...formData, topics: newTopics });
  };

  const handleSubtopicChange = (topicIndex, subIndex, field, value) => {
    const newTopics = [...formData.topics];
    newTopics[topicIndex].subtopics[subIndex][field] = value;
    setFormData({ ...formData, topics: newTopics });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      // 1. Create syllabus
      const sysRes = await api.post('/syllabus', formData);
      const syllabusId = sysRes.data.id;

      // 2. Generate plan
      await api.post('/plan/generate', { syllabus_id: syllabusId });
      
      // 3. Navigate to dashboard
      navigate('/dashboard');
    } catch (err) {
      console.error(err);
      alert('Failed to generate study plan. Check console for details.');
      setLoading(false);
    }
  };

  return (
    <div className="syllabus-container">
      <div className="page-header">
        <h1>Create Study Plan</h1>
        <p className="text-muted">Enter your syllabus details and let AI do the rest.</p>
      </div>

      <form onSubmit={handleSubmit} className="syllabus-form">
        <div className="glass-panel form-section upload-section">
          <h2><FileText size={20} className="inline-icon text-primary"/> Import Syllabus (PDF/PPT)</h2>
          <div className="upload-box">
            <input type="file" id="file-upload" accept=".pdf,.ppt,.pptx" onChange={handleFileUpload} disabled={uploadingDoc} hidden />
            <label htmlFor="file-upload" className="upload-label">
              <Upload size={24} className={uploadingDoc ? 'pulse-anim' : ''} />
              <span>{uploadingDoc ? 'Extracting topics with AI...' : 'Click to upload your syllabus document'}</span>
            </label>
          </div>
          {recentDocs.length > 0 && (
            <div className="recent-docs mt-3">
              <p className="label text-muted" style={{marginBottom: '0.5rem'}}>Or select from recent uploads:</p>
              <div className="recent-docs-list flex gap-2 flex-wrap">
                {recentDocs.map(doc => (
                  <button type="button" key={doc.id} className="btn btn-sm btn-outline" onClick={() => handleSelectRecentDoc(doc)}>
                    {doc.filename}
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>

        <div className="glass-panel form-section">
          <h2>General Info</h2>
          <div className="input-group">
            <label className="label">Subject Name</label>
            <input 
              required
              className="input-field" 
              placeholder="e.g. Advanced Machine Learning"
              value={formData.subject_name}
              onChange={e => setFormData({...formData, subject_name: e.target.value})}
            />
          </div>
          
          <div className="grid-2">
            <div className="input-group">
              <label className="label"><Calendar size={16} className="inline-icon"/> Exam Date</label>
              <input 
                required
                type="date"
                className="input-field" 
                value={formData.exam_date}
                onChange={e => setFormData({...formData, exam_date: e.target.value})}
              />
            </div>
            <div className="input-group">
              <label className="label"><Clock size={16} className="inline-icon"/> Daily Study Hours</label>
              <input 
                required
                type="number"
                min="0.5"
                step="0.5"
                className="input-field" 
                value={formData.daily_study_hours}
                onChange={e => setFormData({...formData, daily_study_hours: parseFloat(e.target.value)})}
              />
            </div>
          </div>
        </div>

        <div className="glass-panel form-section">
          <div className="section-header">
            <h2><BookOpen size={20} className="inline-icon text-primary"/> Topics</h2>
            <button type="button" className="btn btn-secondary btn-sm" onClick={handleAddTopic}>
              <Plus size={16} /> Add Topic
            </button>
          </div>

          <div className="topics-list">
            {formData.topics.map((topic, idx) => (
              <motion.div 
                key={idx}
                className="topic-card"
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
              >
                <div className="topic-header">
                  <div className="topic-title-input">
                    <span className="topic-number">{idx + 1}</span>
                    <input 
                      required
                      className="input-field" 
                      placeholder="Topic Name"
                      value={topic.name}
                      onChange={e => handleTopicChange(idx, 'name', e.target.value)}
                    />
                  </div>
                  {formData.topics.length > 1 && (
                    <button type="button" className="icon-btn danger" onClick={() => handleRemoveTopic(idx)}>
                      <Trash2 size={18} />
                    </button>
                  )}
                </div>

                <div className="topic-meta-grid">
                  <div>
                    <label className="label">Hours</label>
                    <input 
                      type="number" min="0.5" step="0.5" className="input-field"
                      value={topic.estimated_hours}
                      onChange={e => handleTopicChange(idx, 'estimated_hours', parseFloat(e.target.value))}
                    />
                  </div>
                  <div>
                    <label className="label">Difficulty (1-5)</label>
                    <input 
                      type="number" min="1" max="5" className="input-field"
                      value={topic.difficulty}
                      onChange={e => handleTopicChange(idx, 'difficulty', parseInt(e.target.value))}
                    />
                  </div>
                  <div>
                    <label className="label">Priority (1-5)</label>
                    <input 
                      type="number" min="1" max="5" className="input-field"
                      value={topic.priority}
                      onChange={e => handleTopicChange(idx, 'priority', parseInt(e.target.value))}
                    />
                  </div>
                </div>

                {/* Subtopics */}
                <div className="subtopics-section">
                  <div className="subtopics-header">
                    <label className="label">Subtopics (Optional)</label>
                    <button type="button" className="text-btn" onClick={() => handleAddSubtopic(idx)}>
                      + Add Subtopic
                    </button>
                  </div>
                  
                  {topic.subtopics.map((sub, sIdx) => (
                    <div key={sIdx} className="subtopic-row">
                      <div className="tree-line"></div>
                      <input 
                        required
                        className="input-field sub-input" 
                        placeholder="Subtopic Name"
                        value={sub.name}
                        onChange={e => handleSubtopicChange(idx, sIdx, 'name', e.target.value)}
                      />
                    </div>
                  ))}
                </div>
              </motion.div>
            ))}
          </div>
        </div>

        <div className="form-actions">
          <button type="submit" className="btn btn-primary btn-lg w-full" disabled={loading}>
            {loading ? 'AI is generating your plan...' : 'Generate AI Study Plan'}
            {!loading && <SparklesIcon />}
          </button>
        </div>
      </form>
    </div>
  );
}

function SparklesIcon() {
  return (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="m12 3-1.912 5.813a2 2 0 0 1-1.275 1.275L3 12l5.813 1.912a2 2 0 0 1 1.275 1.275L12 21l1.912-5.813a2 2 0 0 1 1.275-1.275L21 12l-5.813-1.912a2 2 0 0 1-1.275-1.275L12 3Z"/>
      <path d="M5 3v4"/><path d="M19 17v4"/><path d="M3 5h4"/><path d="M17 19h4"/>
    </svg>
  );
}

# Study AI

Study AI is an intelligent, AI-powered study planner and tutoring assistant. It helps students automatically organize their coursework, track their progress, and master their subjects using advanced LLM capabilities.

## ✨ Features

- **Smart Syllabus Import**: Upload your `.pdf` or `.pptx` syllabus. The AI will automatically extract the subject, topics, and estimate the hours needed to master them.
- **Dynamic Study Plans**: Generates an actionable daily study plan with prioritized topics and scheduled tasks to ensure you are ready before your exam.
- **Progress Tracking & Motivation**: Keep track of your daily study hours. The dashboard provides a dynamic motivation score and visualizations of your progress.
- **AI Tutor Chatbot**: Chat directly with an AI that has full context of your uploaded syllabus and study plan. Ask questions, clarify concepts, or request examples tailored to your specific coursework.
- **Interactive Quizzes**: Generate AI quizzes on any topic in your syllabus to test your knowledge and track mastery.

## 🛠️ Technology Stack

- **Frontend**: React, Vite, Framer Motion (for premium animations), Lucide React (for icons)
- **Backend**: FastAPI (Python)
- **Database**: MongoDB (via Motor for async support)
- **AI Integration**: Groq API (Llama 3 / Mixtral models for fast inference)

## 🚀 Getting Started

### Prerequisites
- Node.js (v18+)
- Python (3.10+)
- MongoDB Atlas cluster
- Groq API Key

### Backend Setup
1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/Scripts/activate  # On Windows
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Create a `.env` file in the `backend` folder with the following variables:
   ```
   MONGODB_URL=mongodb+srv://<username>:<password>@<cluster-url>/?retryWrites=true&w=majority
   GROQ_API_KEY=your_groq_api_key_here
   DB_NAME=study_ai
   ```
5. Run the FastAPI server:
   ```bash
   uvicorn main:app --reload
   ```
   The backend will be available at `http://localhost:8000`.

### Frontend Setup
1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Run the development server:
   ```bash
   npm run dev
   ```
   The frontend will be available at `http://localhost:5173`.

## 📄 License
This project is for educational purposes.

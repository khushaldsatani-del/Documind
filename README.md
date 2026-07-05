# DocuMind AI

## AI-Powered Intelligent Document Assistant Using Retrieval-Augmented Generation

DocuMind AI is a full-stack AI-powered document assistant that allows users to upload documents and interact with them using natural language. The system supports document chat, summaries, key point extraction, analytics with charts, multi-document comparison, quiz generation, flashcards, and chat export.

The project is built using React.js, FastAPI, PostgreSQL, ChromaDB, and Groq LLM.

---

## Features

### Authentication
- User registration
- User login
- JWT-based protected routes
- Persistent login after refresh
- Secure logout

### Document Management
- Upload PDF, DOCX, TXT, CSV, XLS, and XLSX files
- View uploaded documents
- Search documents in real time
- Delete individual documents
- Delete related chunks, vectors, chats, and generated charts

### AI Chat
- Ask questions about uploaded documents
- Document-specific chat history
- New chat functionality
- Markdown formatted AI answers
- Source-aware responses

### Summary Tool
- Generate structured summaries
- Supports short and detailed summaries
- Works with documents and datasets
- Markdown formatted output

### Key Points Tool
- Extract important points
- Bullet-point format
- Highlights important numbers, names, dates, and findings

### Analytics & Charts
- Analyze CSV and Excel datasets
- Generate statistics and insights
- Create charts automatically
- Store generated charts

### Multi-Document Chat
- Select multiple documents
- Compare documents
- Ask questions across selected files

### Quiz Generator
- Generate MCQ quizzes from documents
- Includes options A, B, C, D
- Provides correct answers and explanations

### Flashcards
- Generate study flashcards
- Useful for revision and learning

### Export Chat
- Export chat conversations as:
  - PDF
  - DOCX
  - Markdown
  - TXT

---

## Technology Stack

### Frontend
- React.js
- Vite
- Axios
- React Router
- React Markdown
- Remark GFM
- Lucide React Icons
- CSS

### Backend
- Python
- FastAPI
- SQLAlchemy
- PostgreSQL
- ChromaDB
- Groq API
- Pandas
- Matplotlib
- ReportLab
- python-docx

### AI / RAG
- Retrieval-Augmented Generation
- Semantic search
- Vector embeddings
- ChromaDB vector store
- Groq LLM for answer generation

---

## Project Structure

```text
DocuMind-AI/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── auth.py
│   │   │   ├── documents.py
│   │   │   ├── chat.py
│   │   │   ├── charts.py
│   │   │   └── exports.py
│   │   │
│   │   ├── ai/
│   │   │   ├── ai_router.py
│   │   │   ├── analytics_service.py
│   │   │   ├── analytics_utils.py
│   │   │   ├── document_classifier.py
│   │   │   ├── multilingual_service.py
│   │   │   └── suggestion_service.py
│   │   │
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── database.py
│   │   │   ├── dependencies.py
│   │   │   └── security.py
│   │   │
│   │   ├── models/
│   │   │   ├── user.py
│   │   │   ├── document.py
│   │   │   ├── document_chunk.py
│   │   │   ├── chat_session.py
│   │   │   ├── chat_message.py
│   │   │   └── generated_chart.py
│   │   │
│   │   ├── schemas/
│   │   │   ├── user_schema.py
│   │   │   ├── auth_schema.py
│   │   │   ├── document_schema.py
│   │   │   └── chat_schema.py
│   │   │
│   │   ├── services/
│   │   │   ├── auth_service.py
│   │   │   ├── document_service.py
│   │   │   ├── text_extraction_service.py
│   │   │   ├── chunk_service.py
│   │   │   ├── vector_service.py
│   │   │   ├── rag_service.py
│   │   │   ├── llm_service.py
│   │   │   ├── chat_memory_service.py
│   │   │   └── export_chat_service.py
│   │   │
│   │   └── main.py
│   │
│   ├── uploads/
│   ├── generated_charts/
│   ├── generated_exports/
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   │   └── api.js
│   │   │
│   │   ├── components/
│   │   │   ├── workspace/
│   │   │   │   ├── Sidebar.jsx
│   │   │   │   ├── MainWorkspace.jsx
│   │   │   │   ├── summary/
│   │   │   │   ├── keypoints/
│   │   │   │   ├── analytics/
│   │   │   │   ├── multidoc/
│   │   │   │   ├── quiz/
│   │   │   │   └── export/
│   │   │   │
│   │   │   └── ProtectedRoute.jsx
│   │   │
│   │   ├── context/
│   │   │   └── AuthContext.jsx
│   │   │
│   │   ├── pages/
│   │   │   ├── Login.jsx
│   │   │   └── Workspace.jsx
│   │   │
│   │   ├── styles/
│   │   │   ├── Login.css
│   │   │   └── Workspace.css
│   │   │
│   │   ├── App.jsx
│   │   └── main.jsx
│   │
│   ├── package.json
│   └── vite.config.js
│
└── README.md



Backend Setup

Go to backend folder:
cd D:\DocuMind-AI\backend

Create virtual environment:
python -m venv venv

Activate virtual environment:
venv\Scripts\activate

Install dependencies:
pip install -r requirements.txt

Create .env file in backend folder:
DATABASE_URL=postgresql://username:password@localhost:5432/documind_ai
SECRET_KEY=your_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=model name

Run backend server:
uvicorn app.main:app --reload

Backend will run at:
http://127.0.0.1:8000

Swagger API documentation:
http://127.0.0.1:8000/docs



Frontend Setup

Go to frontend folder:
cd D:\DocuMind-AI\frontend

Install dependencies:
npm install

Run frontend:
npm run dev


Frontend will run at:
http://localhost:5173


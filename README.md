# Career Consultant RAG Chatbot

This is a full-stack chatbot application built with Next.js, Python (FastAPI), and LangChain. It serves as an advanced "Career Consultant," providing users with job market insights by leveraging a sophisticated Retrieval-Augmented Generation (RAG) pipeline, stateful conversations, and dynamic function calling.

The project demonstrates a complete development lifecycle, from initial scaffolding to implementing advanced AI features, user authentication, and final deployment preparation for platforms like GitHub.

![Chat Interface](./screenshots)

## ✨ Features

This project fulfills a comprehensive set of core and advanced requirements:

* **Advanced RAG Pipeline**:
    * **RAPTOR-style Indexing**: Implemented a multi-layered indexing strategy where documents are chunked and summarized recursively to improve conceptual retrieval.
    * **Robust Hybrid Retrieval**: The system combines direct chunk search with summary-based search to ensure the most relevant context is found.
    * **Source Citation**: The UI accurately displays which documents and pages were used to generate an answer, a critical feature for trustworthy AI.
* **Function Calling**: The agent can use a set of 3 domain-specific tools to fetch dynamic data (e.g., salary estimates, job trends).
* **Full User Authentication**:
    * Secure user registration and login endpoints.
    * JWT (JSON Web Tokens) are used for managing authentication state.
    * Protected chat endpoint accessible only by logged-in users.
* **Stateful Conversations**: The chatbot remembers the history of the conversation to answer follow-up questions contextually.
* **Token & Cost Tracking**: The backend calculates the token usage and estimated cost of each OpenAI API call, which is then displayed in the UI.
* **Conversation Export**: Users can export their entire chat history as a structured JSON file.
* **Personalization**: The chatbot greets users by name upon their first message for a personalized experience.

## 🛠️ Tech Stack

* **Frontend**: Next.js, React, TypeScript, Tailwind CSS
* **Backend**: Python, FastAPI
* **AI/LLM Framework**: LangChain
* **Vector Database**: ChromaDB
* **Database**: SQLite (for user authentication)
* **Authentication**: Passlib (for password hashing), Python-JOSE (for JWTs)

## 📂 Project Structure

```
career-consultant-rag/
├── backend/
│   ├── app/
│   │   ├── auth.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── main.py
│   │   ├── services/
│   │   └── tools/
│   ├── knowledge_base/
│   ├── scripts/
│   └── ...
├── frontend/
│   ├── app/
│   │   ├── (auth)/
│   │   └── page.tsx
│   ├── components/
│   ├── context/
│   └── ...
├── screenshots/
└── README.md
```

## 🚀 Getting Started

Follow these instructions to set up and run the project locally.

### Prerequisites

* Python 3.9+
* Node.js and npm
* An OpenAI API Key

### 1. Backend Setup

```bash
# Navigate to the backend directory
cd backend

# Create and activate a Python virtual environment
python -m venv .venv
# On Windows
.\.venv\Scripts\Activate.ps1
# On macOS/Linux
source .venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt

# Create a .env file from the example
# On Windows
copy .env.example .env
# On macOS/Linux
cp .env.example .env

# Add your OpenAI API Key to the new .env file
# OPENAI_API_KEY="sk-..."

# Ingest your knowledge base document (e.g., future_of_jobs_2023.pdf)
# Make sure your PDF is in the /knowledge_base folder
python -m backend.scripts.ingest_data
```

### 2. Frontend Setup

```bash
# Navigate to the frontend directory
cd frontend

# Install Node.js dependencies
npm install
```

### 3. Running the Application

You will need two separate terminals to run both the backend and frontend servers.

**Terminal 1 (Backend):**
*Ensure your Python virtual environment (`.venv`) is active.*
```bash
uvicorn backend.app.main:app --reload
```
The backend will be running at `http://localhost:8000`.

**Terminal 2 (Frontend):**
```bash
cd frontend
npm run dev
```
The frontend will be running at `http://localhost:3000`.

### Usage

1.  Open your browser and navigate to `http://localhost:3000`.
2.  You will be redirected to the login page.
3.  Click **"Register here"** to create a new account.
4.  After registering, log in with your new credentials.
5.  You can now interact with the chatbot.


# 🧠 Advanced RAG System & Evaluation Dashboard

A production-ready Retrieval-Augmented Generation (RAG) system featuring a real-time streaming chat interface and a dedicated **Evaluation Dashboard** to measure retrieval quality using industry metrics (MRR, nDCG).

---

## ✨ Features

### 1. 💬 AI Chat Interface
* **Real-time Streaming:** Server-Sent Events (SSE) for word-by-word streaming responses.
* **Context Visualization:** See exactly which documents the AI is reading before it answers.
* **Interactive UI:** Built with Next.js, Tailwind CSS, and Framer Motion.

### 2. 📊 Retrieval Evaluation Dashboard
* **Granular Inspection:** Drill down into specific test cases to see why a retrieval failed.
* **Key Metrics:**
    * **MRR (Mean Reciprocal Rank):** How high up the correct document appears.
    * **nDCG:** Quality of ranking.
    * **Keyword Coverage:** Percentage of required keywords found in the retrieved context.
* **Visual Debugging:** View the raw text chunks retrieved for every test question.

---

## 🛠️ Tech Stack

* **Frontend:** Next.js (Pages Router), React, Tailwind CSS, Lucide Icons.
* **Backend:** FastAPI (Python), Uvicorn.
* **RAG Engine:** LangChain, Vector Database (Chroma/FAISS/Pinecone), OpenAI/LiteLLM.
* **Package Manager:** `uv` (Python), `npm` (Node).

---

## 🚀 Getting Started

### Prerequisites
* Python 3.10+
* Node.js 18+
* OpenAI API Key (or equivalent)

---

### 1. Backend Setup (Python)

Navigate to your project root:

```bash
cd E:\RAG-ADVANCED-TECHNIQUES
```

Create a `.env` file in the root if you haven't already:

```env
OPENAI_API_KEY=sk-your-key-here
# Add other vector DB keys if necessary
```

Install dependencies and run the server using `uv`:

```bash
# Install dependencies
uv pip install fastapi uvicorn pydantic langchain openai python-dotenv

# Run the API Server
uv run api/index.py
```

The backend will start at:

```
http://127.0.0.1:8000
```

---

### 2. Frontend Setup (Next.js)

Open a new terminal and navigate to the root (or your nextjs folder):

```bash
# Install dependencies
npm install lucide-react framer-motion clsx tailwind-merge

# Start the Development Server
npm run dev
```

The frontend will start at:

```
http://localhost:3000
```

---

## 📂 Project Structure

```bash
RAG-ADVANCED-TECHNIQUES/
├── api/
│   └── index.py            # FastAPI Backend Entrypoint
├── RAG_implementation/
│   ├── answer.py           # Generation & Retrieval functions
│   └── __init__.py
├── RAG_evaluation/
│   ├── eval.py             # Metric calculations (MRR, nDCG)
│   ├── tests.jsonl         # Test dataset
│   └── __init__.py
├── pages/
│   ├── index.tsx           # Chat Interface (Home)
│   └── dashboard.tsx       # Evaluation Dashboard
├── components/
├── public/
└── .env
```

---

## 🖥️ Usage

### Using the Chat

1. Go to `http://localhost:3000`
2. Type a question about your documents.
3. Watch the system retrieve context and stream the answer.

---

### Running Evaluations

1. Go to `http://localhost:3000/dashboard`
2. You will see test cases loaded from `tests.jsonl`.
3. Click any test case to run a live retrieval evaluation.
4. Inspect the **MRR** and **nDCG** scores.

---

## 🐛 Troubleshooting

### Import Errors in Python

If you see `ModuleNotFoundError`, ensure:

- Your folders contain `__init__.py`
- You are running from the root directory

Correct:

```bash
uv run api/index.py
```

Incorrect:

```bash
cd api
python index.py
```

---

### CORS Errors

If frontend cannot talk to backend, ensure CORS middleware is enabled in `api/index.py`:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## 📌 License

MIT License (or specify your preferred license)

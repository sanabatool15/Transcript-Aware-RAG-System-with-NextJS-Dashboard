import sys
import os
import json
import asyncio
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Body
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from langchain_core.messages import SystemMessage, HumanMessage, convert_to_messages
from RAG_evaluation.eval import RetrievalEval, evaluate_retrieval
from RAG_evaluation.test import load_tests
from RAG_implementation.answer import fetch_context,combined_question,SYSTEM_PROMPT, llm

# --- 2. IMPORTS ---
# --- 3. APP SETUP ---
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 4. DATA MODELS ---

class TestListResponse(BaseModel):
    id: int
    category: str
    question: str
    keywords: List[str]
    reference_answer: str

class RetrievalResultResponse(BaseModel):
    test_id: int
    metrics: RetrievalEval  # <--- This works now because RetrievalEval is imported above
    retrieved_docs: List[str]

class QueryRequest(BaseModel):
    query: str
    history: list = []

# --- 5. ENDPOINTS ---

# CHAT ENDPOINT
async def event_generator(question: str, history: list):
    # Phase 1: Retrieving
    yield f"event: status\ndata: RETRIEVING\n\n"
    await asyncio.sleep(0.1) 

    combined_query = combined_question(question, history)
    docs = fetch_context(combined_query)
    context_text = "\n\n".join(doc.page_content for doc in docs)

    # Send context to frontend
    snippets = [doc.page_content for doc in docs]
    yield f"event: context\ndata: {json.dumps(snippets)}\n\n"

    # Phase 2: Thinking
    yield f"event: status\ndata: THINKING\n\n"
    await asyncio.sleep(0.5)

    final_system_prompt = SYSTEM_PROMPT.format(context=context_text)
    messages = [SystemMessage(content=final_system_prompt)]
    messages.extend(convert_to_messages(history))
    messages.append(HumanMessage(content=question))

    # Phase 3: Answering
    yield f"event: status\ndata: ANSWERING\n\n"

    async for chunk in llm.astream(messages):
        if chunk.content:
            yield f"data: {json.dumps(chunk.content)}\n\n"

@app.post("/api/chat")
async def chat_endpoint(request: QueryRequest):
    return StreamingResponse(
        event_generator(request.query, request.history),
        media_type="text/event-stream"
    )

# EVALUATION ENDPOINTS

@app.get("/api/tests", response_model=List[TestListResponse])
async def get_all_tests():
    """Reads the tests.jsonl file and returns a list of all tests."""
    try:
        tests = load_tests()
        response = []
        for i, test in enumerate(tests):
            response.append(TestListResponse(
                id=i,
                category=test.category,
                question=test.question,
                keywords=test.keywords,
                reference_answer=test.reference_answer
            ))
        return response
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/evaluate", response_model=RetrievalResultResponse)
async def run_evaluation(test_id: int = Body(..., embed=True)):
    """Runs ONLY the retrieval evaluation for a specific test ID."""
    try:
        tests = load_tests()
        if test_id < 0 or test_id >= len(tests):
            raise HTTPException(status_code=404, detail="Test ID not found")
        
        test_case = tests[test_id]

        # Run evaluation logic
        metrics = evaluate_retrieval(test_case)

        # Fetch actual doc text for display
        raw_docs = fetch_context(test_case.question)
        doc_texts = [doc.page_content for doc in raw_docs]
        print(f"retrieved docs for test {test_id}: {doc_texts}")
        print(f"retrieval question: {test_case.question}")
        return RetrievalResultResponse(
            test_id=test_id,
            metrics=metrics,
            retrieved_docs=doc_texts
        )

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    # Host 0.0.0.0 allows external access, 127.0.0.1 is safer for local only
    uvicorn.run(app, host="127.0.0.1", port=8000)
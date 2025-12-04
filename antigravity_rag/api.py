from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import List
import shutil
import os
from . import get_response, ingest_and_index

app = FastAPI(title="Antigravity RAG Chatbot")

class ChatRequest(BaseModel):
    session_id: str
    message: str
    company_id: int = 1

@app.post("/chat")
async def chat(request: ChatRequest):
    try:
        response = await get_response(request.session_id, request.message, request.company_id)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/ingest")
async def ingest(files: List[UploadFile] = File(...)):
    temp_paths = []
    try:
        for file in files:
            temp_path = f"temp_{file.filename}"
            with open(temp_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            temp_paths.append(temp_path)
        
        result = ingest_and_index(temp_paths)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        for path in temp_paths:
            if os.path.exists(path):
                os.remove(path)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

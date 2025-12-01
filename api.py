import os
import shutil
from typing import List, Optional
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
from ingest import KnowledgeBase
from qa_agent import QAAgent

# Load environment variables
load_dotenv()

app = FastAPI(title="Autonomous QA Agent API")

# Global instances (in a real production app, use dependency injection or a database)
kb = KnowledgeBase()
agent = None
target_html_content = ""

class TestPlanRequest(BaseModel):
    query: str

class ScriptRequest(BaseModel):
    test_case: str

@app.post("/ingest")
async def ingest_documents(files: List[UploadFile] = File(...)):
    """
    Uploads and processes support documents (PDF, MD, TXT, HTML) into the Vector DB.
    """
    global agent
    
    # Save uploaded files temporarily
    temp_dir = "temp_api_uploads"
    os.makedirs(temp_dir, exist_ok=True)
    
    saved_files = []
    try:
        for file in files:
            file_path = os.path.join(temp_dir, file.filename)
            with open(file_path, "wb") as f:
                content = await file.read()
                f.write(content)
            saved_files.append(file_path)
        
        # We need to modify KnowledgeBase.load_documents to accept paths, 
        # or we can just instantiate loaders here. 
        # To keep it clean, let's update ingest.py to handle paths or file-like objects better.
        # For now, we will rely on the fact that ingest.py was written to take Streamlit UploadedFile objects.
        # We need to refactor ingest.py slightly or mock the object.
        # Let's refactor ingest.py to take file paths for better separation.
        
        # Actually, let's just re-implement the loading logic here using the helper from ingest.py
        # BUT, to respect the "Modular" requirement, I should update ingest.py to be more generic.
        # For this step, I will assume ingest.py is updated to accept file paths.
        
        # Wait, I can't update ingest.py in the same step easily without context switching.
        # I will update ingest.py in the next tool call.
        # For now, I'll write the API assuming ingest.py has a method `process_files_from_paths`.
        
        msg = kb.build_knowledge_base_from_paths(saved_files)
        
        # Initialize Agent
        retriever = kb.get_retriever()
        agent = QAAgent(retriever)
        
        return {"message": msg, "status": "success"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)

@app.post("/target")
async def upload_target(file: UploadFile = File(...)):
    """
    Uploads the target HTML file for script generation context.
    """
    global target_html_content
    try:
        content = await file.read()
        target_html_content = content.decode("utf-8")
        return {"message": f"Target HTML '{file.filename}' loaded successfully.", "length": len(target_html_content)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/plan")
async def generate_plan(request: TestPlanRequest):
    """
    Generates a test plan based on the query and ingested knowledge base.
    """
    global agent
    if not agent:
        raise HTTPException(status_code=400, detail="Knowledge Base not initialized. Please ingest documents first.")
    
    try:
        plan = agent.generate_test_plan(request.query)
        return {"plan": plan}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/script")
async def generate_script(request: ScriptRequest):
    """
    Generates a Selenium script for a specific test case.
    """
    global agent, target_html_content
    if not agent:
        raise HTTPException(status_code=400, detail="Agent not initialized.")
    if not target_html_content:
        raise HTTPException(status_code=400, detail="Target HTML not uploaded.")
        
    try:
        script = agent.generate_selenium_script(request.test_case, target_html_content)
        return {"script": script}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/clear")
async def clear_db():
    msg = kb.clear_database()
    return {"message": msg}

@app.get("/health")
async def health_check():
    return {"status": "active", "kb_initialized": agent is not None, "target_loaded": bool(target_html_content)}

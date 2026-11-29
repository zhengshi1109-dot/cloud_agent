from fastapi import FastAPI, Depends, Query
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from pathlib import Path
import os
import uuid
from database import get_db, SessionModel, MessageModel
from agent_runner import run_aider
from file_api import router as file_router

app = FastAPI(title="云端Agent工作台")
app.include_router(file_router, prefix="/api/files")

BASE_WORKSPACE = Path("./workspace")
BASE_WORKSPACE.mkdir(exist_ok=True)

AGENT_API_KEY = os.getenv("AGENT_API_KEY", "")
AGENT_BASE_URL = os.getenv("AGENT_BASE_URL", "")
AGENT_MODEL_NAME = os.getenv("AGENT_MODEL_NAME", "openai/linext-5.3-luna")


@app.post("/api/session/new")
def new_session(db: Session = Depends(get_db)):
    s = SessionModel(title=f"会话 {str(uuid.uuid4())[:6]}")
    db.add(s)
    db.commit()
    db.refresh(s)
    (BASE_WORKSPACE / s.id).mkdir(exist_ok=True)
    return {"session_id": s.id, "title": s.title}


@app.get("/api/session/list")
def list_sessions(db: Session = Depends(get_db)):
    return db.query(SessionModel).order_by(SessionModel.updated_at.desc()).all()


@app.get("/api/messages")
def get_messages(session_id: str, db: Session = Depends(get_db)):
    return db.query(MessageModel).filter(MessageModel.session_id == session_id).order_by(MessageModel.created_at).all()


@app.get("/api/agent/stream")
async def agent_stream(
    session_id: str,
    prompt: str = Query(...),
    filename: str = Query(default=None),
    db: Session = Depends(get_db)
):
    ws_dir = BASE_WORKSPACE / session_id

    # 如果传了文件名，读取文件内容并组装prompt
    if filename:
        file_path = ws_dir / filename
        if file_path.exists():
            try:
                file_content = file_path.read_text(encoding="utf-8")
            except Exception:
                file_content = "[二进制文件，无法读取文本内容]"
            prompt = f"""
下面是待分析的文件【{filename}】内容：
```
{file_content}
```
用户指令：{prompt}
"""

    # 保存用户消息
    user_msg = MessageModel(session_id=session_id, role="user", content=prompt)
    db.add(user_msg)
    db.commit()

    async def event_generator():
        full_log = ""
        async for chunk in run_aider(
            ws_dir,
            prompt,
            AGENT_BASE_URL,
            AGENT_API_KEY,
            AGENT_MODEL_NAME
        ):
            full_log += chunk
            yield f"data: {chunk}\n\n"
        agent_msg = MessageModel(session_id=session_id, role="agent", content="", log=full_log)
        db.add(agent_msg)
        db.commit()

    return StreamingResponse(event_generator(), media_type="text/event-stream")


# 托管前端静态页面
app.mount("/", StaticFiles(directory="../frontend", html=True), name="static")

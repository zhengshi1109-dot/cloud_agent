from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from pathlib import Path
import os

router = APIRouter()
BASE_WORKSPACE = Path("./workspace")

@router.post("/upload")
async def upload_file(session_id: str, file: UploadFile = File(...)):
    target_dir = BASE_WORKSPACE / session_id
    target_dir.mkdir(parents=True, exist_ok=True)
    safe_name = file.filename
    target_path = target_dir / safe_name
    try:
        with target_path.open("wb") as f:
            f.write(await file.read())
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"保存失败: {str(e)}")
    return {"ok": True, "filename": safe_name}

@router.get("/list")
def list_files(session_id: str):
    sp = BASE_WORKSPACE / session_id
    if not sp.exists():
        return []
    items = []
    for f in sp.iterdir():
        if f.is_file():
            items.append(f.name)
    return items

@router.get("/download")
def download_file(session_id: str, filename: str):
    fp = BASE_WORKSPACE / session_id / filename
    if not fp.exists():
        raise HTTPException(status_code=404, detail="文件不存在")
    return FileResponse(fp, filename=filename)

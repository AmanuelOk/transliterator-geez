from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
import edge_tts
import uuid
import os
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from pathlib import Path
from uuid import uuid4
import aiofiles
import asyncio

from fastapi import FastAPI, File, UploadFile, HTTPException
from PIL import Image
from image_to_text.text_recognizer import image_to_text
import json as JSON

class Message(BaseModel):
    geez: str
    english: str

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # allow all origins (DEV ONLY)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
UNICODE_VOICES = {
    "am-ET-AmehaNeural",
    "am-ET-MekdesNeural"
}


class TTSRequest(BaseModel):
    text: str
    voice: str = "en-US-JennyNeural"
@app.options("/tts")
async def options():
    return {"message": "OK"}


@app.post("/tts")
async def tts(req: TTSRequest):
    filename = f"/tmp/{uuid.uuid4()}.mp3"

    text = req.text
    print(f"text: {text}")
    # ✅ If voice is "unicode flagged", simulate UTF-16 conversion
    if req.voice in UNICODE_VOICES:
        text = text.encode("utf-16").decode("utf-16")
        print(f"text: {text}")
    try:
        communicate = edge_tts.Communicate(
            text=text,
            voice=req.voice,
        )

        await communicate.save(filename)

        if not os.path.exists(filename):
            raise HTTPException(500, "Audio file not generated")

        return FileResponse(
            filename,
            media_type="audio/mpeg",
            filename="speech.mp3"
        )

    except Exception as e:
        raise HTTPException(500, str(e))

@app.get("/video")
def stream_video():
    def iterfile():
        with open("video/sample.mp4", "rb") as video:
            yield from video

    return StreamingResponse(iterfile(), media_type="video/mp4")

app.mount("/stream2", StaticFiles(directory="video"), name="stream")

@app.get("/stream")
def stream():
    return RedirectResponse(
        "https://test-streams.mux.dev/x36xhzz/x36xhzz.m3u8"
    )

from pathlib import Path
from uuid import uuid4
import os

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

@app.post("/upload")
async def upload_image(file: UploadFile = File(...), lang: str = "eng"):
    supported_langs = {"eng", "amh"}

    if lang not in supported_langs:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported language. Supported languages: {supported_langs}",
        )

    if not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail="Only image uploads are allowed",
        )

    filename = f"{uuid4()}-{file.filename}"
    filepath = UPLOAD_DIR / filename

    try:
        contents = await file.read()

        with open(filepath, "wb") as f:
            f.write(contents)

        image = Image.open(filepath)
        text = image_to_text(filepath, lang=lang)

        return {
            "filename": filename,
            "width": image.width,
            "height": image.height,
            "format": image.format,
            "text": text,
            "size_bytes": len(contents),
        }

    finally:
        if filepath.exists():
            filepath.unlink()  # delete file

@app.post("/save")
async def translate(req: Message):
    english = req.english
    geez = req.geez
    asyncio_lock = asyncio.Lock()
    async with asyncio_lock:
        async with aiofiles.open("data/translation.txt", "a") as file:
            # await file.write(JSON.dumps({"geez": geez, "english": english}, ensure_ascii=False) + "\n")
            await file.write(f"""<sos>\n### User\n{geez}\n### Assistant\n{english}\n<eos>\n""")
        return { "message": "ok" }
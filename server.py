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
        with open("../../video/sample.mp4", "rb") as video:
            yield from video

    return StreamingResponse(iterfile(), media_type="video/mp4")

app.mount("/stream2", StaticFiles(directory="../../video"), name="stream")

@app.get("/stream")
def stream():
    return RedirectResponse(
        "https://test-streams.mux.dev/x36xhzz/x36xhzz.m3u8"
    )
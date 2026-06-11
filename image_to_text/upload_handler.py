# from pathlib import Path
# from uuid import uuid4

# from fastapi import FastAPI, File, UploadFile, HTTPException
# from PIL import Image

# app = FastAPI()

# UPLOAD_DIR = Path("uploads")
# UPLOAD_DIR.mkdir(exist_ok=True)


# @app.post("/upload")
# async def upload_image(file: UploadFile = File(...)):
#     if not file.content_type.startswith("image/"):
#         raise HTTPException(
#             status_code=400,
#             detail="Only image uploads are allowed",
#         )

#     filename = f"{uuid4()}-{file.filename}"
#     filepath = UPLOAD_DIR / filename

#     contents = await file.read()

#     with open(filepath, "wb") as f:
#         f.write(contents)

#     image = Image.open(filepath)
#     text = image_to_text(filepath)
#     return {
#         "filename": filename,
#         "width": image.width,
#         "height": image.height,
#         "format": image.format,
#         "text": text,
#         "size_bytes": len(contents),
#     }
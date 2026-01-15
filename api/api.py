from fastapi import FastAPI, File, UploadFile, Form, HTTPException, Response
from sqlalchemy import create_engine, Column, Integer, String, LargeBinary
from sqlalchemy.orm import sessionmaker, declarative_base
import os

from utils import is_allowed_extension, generate_file_path, save_file_to_disk

DATABASE_URL = "postgresql+psycopg2://postgres:TimPA%40%23%252025@localhost:5432/files"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Upload(Base):
    __tablename__ = "uploads"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    file_name = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_bytes = Column(LargeBinary, nullable=False)

Base.metadata.create_all(bind=engine)

app = FastAPI()

@app.post("/upload/")
async def upload_file(
    file: UploadFile = File(...),
    name: str = Form(...)
):
    if not is_allowed_extension(file.filename):
        raise HTTPException(status_code=400, detail="Unsupported file type.")

    file_bytes = await file.read()
    file_path = generate_file_path(file.filename)

    db = SessionLocal()
    upload_entry = Upload(
        name=name,
        file_name=file.filename,
        file_path=file_path,
        file_bytes=file_bytes,
    )
    db.add(upload_entry)
    db.commit()
    db.refresh(upload_entry)
    db.close()
    return {
        "id": upload_entry.id,
        "filename": file.filename,
        "name": name,
        "file_path": file_path
    }

@app.get("/uploads/")
def get_uploads():
    db = SessionLocal()
    uploads = db.query(Upload).all()
    db.close()
    return [
        {
            "id": upload.id,
            "name": upload.name,
            "file_name": upload.file_name,
            "file_path": upload.file_path
        }
        for upload in uploads
    ]

@app.get("/download/{id}")
def download_file(id: int):
    db = SessionLocal()
    upload = db.query(Upload).filter(Upload.id == id).first()
    db.close()
    if not upload:
        raise HTTPException(status_code=404, detail="File not found")
    # Save the file to disk when it is downloaded
    # save_file_to_disk(upload.file_path, upload.file_bytes)
    return Response(
        content=upload.file_bytes,
        media_type="application/octet-stream",
        headers={
            "Content-Disposition": f'attachment; filename="{upload.file_name}"'
        }
    )
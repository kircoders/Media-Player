import os

ALLOWED_EXTENSIONS = {
    ".mp3",
    ".mp4",
    ".jpg",
    ".jpeg",
    ".png"
}

def is_valid_upload(file_path: str, name: str):
    if not file_path:
        return False, "No file selected."
    if not name:
        return False, "Name is required."
    ext = os.path.splitext(file_path)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        return False, "Unsupported file type."
    return True, None

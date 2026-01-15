import os

# allowed extensions
ALLOWED_EXTENSIONS = {
    ".mp3",
    ".mp4",
    ".jpg",
    ".jpeg",
    ".png"
}

def is_allowed_extension(filename: str) -> bool:
    ext = os.path.splitext(filename)[1].lower() # split the text (e.g. [ (song), (mp3)]), gets the second one, ensures it's lower
    return ext in ALLOWED_EXTENSIONS # check if it's allowed 

def generate_file_path(filename: str) -> str:
    return os.path.join("C:\\Temp", filename) # takes the filename string, and then joins that with "C:\\Temp"

def save_file_to_disk(path: str, file_bytes: bytes):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(file_bytes)




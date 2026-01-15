import sys
from pathlib import Path

# Add project root to sys.path so the import works
sys.path.append(str(Path(__file__).resolve().parents[2]))

from api.utils import is_allowed_extension, generate_file_path, save_file_to_disk

# this is a unit test because it's only testing the generate file path function
def test_generate_file_path():
    assert generate_file_path("song.mp3") == "C:\\Temp\\song.mp3"
    assert generate_file_path("track.mp4") == "C:\\Temp\\track.mp4"

# this is a unit test because it's only testing the is_allowed_extension function
def test_is_allowed_extension():
    assert is_allowed_extension("song.mp3") is True
    assert is_allowed_extension("video.mp4") is True
    assert is_allowed_extension("audio.MP3") is True  

# this is a unit test because it's only testing the is_allowed_extension function
def test_is_not_allowed_extension():
    assert is_allowed_extension("track.wav") is False
    assert is_allowed_extension("video.pdf") is False
    assert is_allowed_extension("track.WAV") is False

# this is a unit test because it's only testing the save file to disk function
def test_save_file_to_disk(tmp_path):
    test_path = tmp_path / "testfile.mp3"
    content = b"hello world"
    save_file_to_disk(str(test_path), content)
    assert test_path.read_bytes() == content 

# UNIT TESTS FOR BACKEND HELPERS
#
# What these tests do:
# - Test individual helper functions in isolation (no FastAPI, no database, no file uploads).
# - Ensure that file extension validation, file path generation, and file writing logic work as expected.
#
# Why we are doing this:
# - Unit tests catch bugs in small, reusable pieces of logic.
# - They are fast, reliable, and easy to debug because they don't depend on external systems.
#
# Why we can't do more unit tests:
# - Most of the backend logic (API endpoints, database operations, file uploads/downloads) depends on FastAPI, the database, or the file system.
# - Testing those requires integration tests, not unit tests.
# - GUI (Tkinter) code is also not unit tested directly; only logic extracted from it can be unit tested.



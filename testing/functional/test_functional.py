# FUNCTIONAL TESTS FOR BACKEND HELPERS
#
# These tests check workflows or features using multiple helper functions together,
# but do NOT use the API endpoints or database. They test business logic as a "black box."

import sys
from pathlib import Path

# Add project root to sys.path so the import works
sys.path.append(str(Path(__file__).resolve().parents[2]))

from api.utils import is_allowed_extension, generate_file_path, save_file_to_disk

# this is a functional test because it tests MULTIPLE functionalities, AND it is not an
# integration test because we aren't calling actual API endpoints, nor are we using 
# an actual database 

def test_full_upload_workflow(tmp_path):
    # Simulate user input
    file_name = "track.mp3"
    user_name = "Alice"
    file_bytes = b"music bytes"

    # test the is_allowed_extension file from api/utils.py
    assert is_allowed_extension(file_name)
 
    # generate a file path, and then check if it ends with the file name (this is a custom
    # python function, it is not created in this app)
    file_path = tmp_path / file_name
    assert str(file_path).endswith(file_name)

    # test the save_file_to_disk
    save_file_to_disk(str(file_path), file_bytes)
    assert file_path.read_bytes() == file_bytes

   # save the metadata as a dictionary in python
    upload_metadata = {
        "name": user_name,
        "file_name": file_name,
        "file_path": str(file_path)
    }

    # here we are just checking if the upload metadata is correct, no functions
    # we wrote are being called
    assert upload_metadata["name"] == "Alice"
    assert upload_metadata["file_name"] == "track.mp3"
    assert upload_metadata["file_path"].endswith("track.mp3")

    # here we are just checking that the bytes "downloaded" correctly
    downloaded_bytes = file_path.read_bytes()
    assert downloaded_bytes == file_bytes

# FUNCTIONAL TESTS FOR BACKEND HELPERS
#
# What these tests do:
# - Test workflows or features that use multiple helper functions together, simulating real user actions.
# - Do NOT use API endpoints, FastAPI, or the database—only business logic and file operations.
#
# Why we are doing this:
# - Functional tests ensure that a sequence of logic (a feature or workflow) works as expected when helpers are combined.
# - They help catch bugs that might not appear when testing each function in isolation.
#
# Why we don't do more here:
# - Functional tests do not cover the full backend stack (API, DB, file uploads/downloads).
# - For full system testing, we rely


# UNIT TESTS FOR FRONTEND HELPERS
#
# These tests check isolated logic functions used by the Tkinter frontend.
# They do NOT test GUI widgets or event handlers directly. Those would need more complicated libraries and processes

import sys
from pathlib import Path

# Add project root to sys.path so the import works
sys.path.append(str(Path(__file__).resolve().parents[2]))

from frontend.utils import is_valid_upload

def test_is_valid_upload_empty_fields():
    valid, error = is_valid_upload("", "Alice")
    assert valid is False
    assert error is not None

def test_is_valid_upload_invalid_extension():
    # Should fail if file extension is not allowed
    assert is_valid_upload("song.txt", "Alice") == (False, "Unsupported file type.")

def test_is_valid_upload_valid():
    valid, error = is_valid_upload("song.mp3", "Alice")
    assert valid is True

# UNIT TESTS FOR FRONTEND HELPERS
#
# What these tests do:
# - Test isolated logic functions used by the Tkinter frontend, such as validation helpers.
# - Ensure that input validation works as expected for different scenarios.
#
# Why we are doing this:
# - Unit tests for frontend logic help catch bugs early and ensure consistent behavior.
# - By extracting logic from GUI event handlers, we make it possible to test important features without needing to automate the GUI.
#
# Why we don't do more here:
# - These tests do NOT cover GUI widgets, event handlers, or user interactions.
# - Testing actual Tkinter GUI behavior would require specialized GUI automation tools, which are more complex and outside the scope of unit
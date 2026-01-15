import subprocess   # Used to start external processes (backend server, frontend GUI)
import time         # Used to add delays/waits between steps
import os           # Used to handle file paths
import requests     # Used to make HTTP requests to verify backend uploads
from pywinauto.application import Application  # Controls GUI applications
from pywinauto import Desktop                 # Access all top-level windows
import pyautogui    # Simulates mouse and keyboard actions
from pywinauto.timings import wait_until_passes

# === Paths and test data ===
TEST_FILE_PATH = os.path.abspath("testing/test_files/test_upload.mp3")  # Absolute path to test upload file
TEST_USER_NAME = "ourtestfile"                                          # Username to type in the GUI
DOWNLOADED_FILE_PATH = os.path.abspath("testing/test_files/downloaded_test_upload.mp3")  # Where the download is saved

# === 1. Start FastAPI server ===
server_proc = subprocess.Popen( # module for running other programs from python
    ["uvicorn", "api.api:app", "--reload"],  # Command to run uvicorn server for the FastAPI app
    stdout=subprocess.PIPE,                  # Capture server stdout
    stderr=subprocess.PIPE                   # Capture server stderr
)
time.sleep(3)  # Wait 3 seconds for server to start

try:
    # === 2. Start Tkinter frontend ===
    frontend_proc = subprocess.Popen(
        ["python", "frontend/frontend.py"],  # Command to start frontend GUI
        stdout=subprocess.PIPE,              # Capture frontend stdout
        stderr=subprocess.PIPE               # Capture frontend stderr
    )

    app = wait_until_passes(
        timeout=15,
        retry_interval=1,
        func=lambda: Application(backend="win32").connect(process=frontend_proc.pid)
    )

    # === 3. Connect to frontend window ===
    app = Application(backend="win32").connect(process=frontend_proc.pid)  # Connect pywinauto to Tkinter process, using win32, which means using the native windows API to find GUI elements
    window = app.window(title_re="File Uploader")                           # Get the main window object by title regex

    print("\n[INFO] GUI Control Identifiers:")
    window.print_control_identifiers()  # Print all child controls in the GUI for debugging

    # === 4. Find all buttons in the GUI ===
    buttons = window.descendants(class_name="Button")  # Get all button controls
    print(f"\n[INFO] Found {len(buttons)} buttons:")
    for i, btn in enumerate(buttons):                  # Print each button's index and text
        print(f"  Button {i}: '{btn.window_text()}'")

    if len(buttons) < 3:  # Safety check: we expect at least 3 buttons
        raise Exception("Not enough buttons found. Check frontend layout.")

    # === 5. Click the "Browse" button ===
    print("[INFO] Clicking 'Browse' button...")
    buttons[2].click_input()  # Click the button (the 3rd button in this case)
    time.sleep(1)              # Wait a second for the file dialog to appear

    # === 6. Handle native file dialog ===
    print("[INFO] Handling file dialog...")
    file_dialog = Desktop(backend="win32").window(title_re="Open")  # Find file dialog window by title
    file_dialog.wait('visible', timeout=5)                          # Wait until dialog is visible (max 5s)

    # Type the file path in the dialog
    filename_edit = file_dialog.child_window(class_name="Edit", found_index=0)  # Locate file path edit field
    filename_edit.set_focus()                     # Focus the edit field
    filename_edit.type_keys(TEST_FILE_PATH, with_spaces=True)  # Type full file path
    time.sleep(0.5)                               # Short pause to ensure text entry

    # Click the "Open" button in the file dialog
    dialog_buttons = file_dialog.descendants(class_name="Button")  # Get all buttons in dialog
    open_button = next(
        (btn for btn in reversed(dialog_buttons)  # Iterate in reverse (bottom-right button is usually last)
         if btn.is_visible() and btn.rectangle().bottom > 400),  # Extra check for visible button
        None
    )
    if open_button:
        open_button.click_input()  # Click "Open" to confirm file selection
    else:
        raise Exception("Could not find 'Open' button in file dialog.")
    time.sleep(1)  # Wait for file to be loaded in GUI

    # === 7. Type username using pyautogui ===
    print(f"[INFO] Typing user name '{TEST_USER_NAME}' with pyautogui...")
    win_rect = window.rectangle()                # Get window coordinates
    entry_x = win_rect.left + (win_rect.width() // 2)  # Estimate X position for entry field
    entry_y = win_rect.top + 80                   # Estimate Y position for entry field
    print(f"[DEBUG] Moving mouse to: ({entry_x}, {entry_y})")
    pyautogui.moveTo(entry_x, entry_y, duration=1)  # Move mouse to field
    time.sleep(2)                                    # Pause for visual confirmation

    pyautogui.click(entry_x, entry_y)               # Click entry field
    time.sleep(0.5)
    pyautogui.typewrite(TEST_USER_NAME, interval=0.05)  # Type username slowly
    time.sleep(1)                                   # Wait a moment

    # === 8. Click "Upload" button ===
    print("[INFO] Clicking 'Upload' button...")
    buttons[0].click_input()  # Click the first button (Upload)
    time.sleep(3)              # Wait for upload to complete

    # === 9. Handle optional success popup ===
    try:
        msg_box = app.window(title_re="Success")  # Try to find a success popup
        if "Successfully Uploaded" in msg_box.window_text():  # Check message
            print("[INFO] Upload successful.")
            msg_box.child_window(title="OK", class_name="Button").click_input()  # Close popup
    except Exception as e:
        print("[WARN] No success popup:", e)  # Popup might not appear, that's fine

    # === 10. Verify upload using backend API ===
    print("[INFO] Verifying upload using backend API...")
    response = requests.get("http://127.0.0.1:8000/uploads/")  # Request list of uploaded files
    response.raise_for_status()                                 # Raise error if request fails
    uploads = response.json()                                   # Parse JSON response
    print("[DEBUG] Uploads from API:", uploads)
    found = any("test_upload.mp3" in upload["file_name"] for upload in uploads)  # Check for test file
    if found:
        print("[INFO] Uploaded file found in backend uploads list.")
    else:
        raise AssertionError("Uploaded file not found in backend uploads list.")  # Fail test

    time.sleep(2)  # Short pause

    # === 11. Validate downloaded file ===
    print("[INFO] Verifying downloaded file...")
    if os.path.exists(DOWNLOADED_FILE_PATH):                  # Check file exists
        with open(TEST_FILE_PATH, "rb") as orig, open(DOWNLOADED_FILE_PATH, "rb") as down:
            assert orig.read() == down.read(), "Downloaded file mismatch!"  # Compare file contents
        print("[SUCCESS] Downloaded file matches original.")
    else:
        raise FileNotFoundError("Downloaded file not found!")  # Fail if file missing

finally:
    # === Cleanup: terminate processes ===
    print("[INFO] Cleaning up...")
    frontend_proc.terminate()  # Close frontend GUI
    server_proc.terminate()    # Stop backend server
    time.sleep(1)              # Give OS a moment to clean up

# ===============================
# Imports
# ===============================

# Tkinter = built-in Python GUI toolkit
import tkinter as tk

# File dialogs (open file) + popups (error/info boxes)
from tkinter import filedialog, messagebox

# HTTP client used to talk to the FastAPI backend
import requests

# OS-level utilities (paths, environment variables, file launching)
import os

# Silence VLC logging spam in the terminal
os.environ["VLC_VERBOSE"] = "-1"

# Python bindings for VLC media engine (used ONLY for MP3 audio)
import vlc

# Allows background tasks so the GUI does not freeze
import threading

# Used to safely store downloaded files in the system temp directory
import tempfile

# Used to launch external programs (VLC for MP4)
import subprocess

# Custom validation helper (your own code)
from utils import is_valid_upload


class FileUploaderApp:
    """
    Main Tkinter application class.

    Responsibilities:
    - Build and manage the GUI
    - Upload files to FastAPI backend
    - Fetch uploaded file metadata
    - Download files
    - Play media using the appropriate system
    """

    def __init__(self, root):
        # -------------------------------
        # App + state initialization
        # -------------------------------

        # Store reference to the Tk root window
        self.root = root

        # Set the window title
        self.root.title("File Uploader")

        # Tkinter variable to store selected file path
        self.file_path = tk.StringVar()

        # Tkinter variable to store user-entered name
        self.name_var = tk.StringVar()

        # Holds the active VLC MediaPlayer instance (MP3 only)
        self.vlc_instance = None

        # Register a custom cleanup method when the window is closed
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        # -------------------------------
        # File selection UI
        # -------------------------------

        # Label above the file picker
        tk.Label(root, text="Select File:").pack(pady=(10, 0))

        # Frame to hold the entry + browse button side-by-side
        file_frame = tk.Frame(root)
        file_frame.pack(pady=2)

        # Read-only entry showing the selected file path
        tk.Entry(
            file_frame,
            textvariable=self.file_path,  # bound to file_path variable
            width=40,
            state='readonly'              # prevents manual editing
        ).pack(side=tk.LEFT)

        # Button that opens the file picker dialog
        tk.Button(
            file_frame,
            text="Browse",
            command=self.browse_file      # calls browse_file()
        ).pack(side=tk.LEFT, padx=5)

        # -------------------------------
        # Name + upload UI
        # -------------------------------

        # Label for the name field
        tk.Label(root, text="Name:").pack()

        # Entry where the user types a name
        tk.Entry(
            root,
            textvariable=self.name_var,
            width=40
        ).pack(pady=2)

        # Upload button
        tk.Button(
            root,
            text="Upload",
            command=self.upload_file      # sends file to backend
        ).pack(pady=(2, 10))

        # -------------------------------
        # Uploaded files list + controls
        # -------------------------------

        # Label above the uploads list
        tk.Label(root, text="Uploaded Files:").pack(pady=(10, 0))

        # Listbox showing uploaded file metadata
        self.uploads_listbox = tk.Listbox(root, width=60)
        self.uploads_listbox.pack(pady=2)

        # Button to stop MP3 audio playback
        # (MP3 has no window, so this is required)
        tk.Button(
            root,
            text="Stop Audio",
            command=self.stop_audio
        ).pack(pady=(0, 10))

        # Button to refresh the uploads list
        tk.Button(
            root,
            text="Refresh List",
            command=self.refresh_uploads
        ).pack(pady=(2, 10))

        # Double-clicking a list item downloads & opens it
        self.uploads_listbox.bind(
            "<Double-1>",
            self.download_and_play_file
        )

        # Load the uploads list when the app starts
        self.refresh_uploads()

    # ======================================================
    # Helper / lifecycle methods
    # ======================================================

    def safe_messagebox(self, func, *args):
        """
        Tkinter is NOT thread-safe.

        This method schedules messagebox calls
        to run safely on the main UI thread.
        """
        self.root.after(0, lambda: func(*args))

    def on_close(self):
        """
        Runs when the window is closed.

        Ensures:
        - Audio playback stops
        - VLC resources are released
        """
        if self.vlc_instance:
            self.vlc_instance.stop()
            self.vlc_instance.release()
            self.vlc_instance = None

        # Destroy the Tkinter window
        self.root.destroy()

    def stop_audio(self):
        """
        Stops MP3 playback.

        Required because audio has no GUI window.
        """
        if self.vlc_instance:
            self.vlc_instance.stop()
            self.vlc_instance.release()
            self.vlc_instance = None

    # ======================================================
    # File browsing
    # ======================================================

    def browse_file(self):
        """
        Opens a file picker dialog
        and stores the selected file path.
        """
        file_path = filedialog.askopenfilename()

        # Only update if a file was selected
        if file_path:
            self.file_path.set(file_path)

    # ======================================================
    # Upload logic
    # ======================================================

    def upload_file(self):
        """
        Uploads the selected file and name
        to the FastAPI backend.
        """
        # Get user input values
        file_path = self.file_path.get()
        name = self.name_var.get()

        # Validate inputs before uploading
        valid, error = is_valid_upload(file_path, name)
        if not valid:
            messagebox.showerror("Error", error)
            return

        try:
            # Open file in binary mode
            with open(file_path, "rb") as f:
                files = {
                    "file": (
                        os.path.basename(file_path),  # filename only
                        f,                            # file data
                        "application/octet-stream"   # generic binary MIME
                    )
                }

                # Form data (name field)
                data = {"name": name}

                # POST request to backend
                response = requests.post(
                    "http://127.0.0.1:8000/upload/",
                    files=files,
                    data=data
                )

            # Handle backend response
            if response.status_code == 200:
                messagebox.showinfo("Success", "Successfully Uploaded!")
                self.refresh_uploads()
            else:
                messagebox.showerror("Upload Failed", response.text)

        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ======================================================
    # Fetch uploads list
    # ======================================================

    def refresh_uploads(self):
        """
        Fetches uploaded file metadata from the backend
        and displays it in the listbox.
        """
        # Clear existing list items
        self.uploads_listbox.delete(0, tk.END)

        try:
            # GET request to fetch uploads
            response = requests.get(
                "http://127.0.0.1:8000/uploads/"
            )

            if response.status_code != 200:
                self.uploads_listbox.insert(
                    tk.END,
                    "Failed to fetch uploads."
                )
                return

            uploads = response.json()

            if not uploads:
                self.uploads_listbox.insert(
                    tk.END,
                    "No uploads yet."
                )
                return

            # Populate listbox
            for upload in uploads:
                display = (
                    f"ID: {upload['id']} | "
                    f"Name: {upload['name']} | "
                    f"File: {upload['file_name']} | "
                    f"Path: {upload['file_path']}"
                )
                self.uploads_listbox.insert(tk.END, display)

        except Exception as e:
            self.uploads_listbox.insert(
                tk.END,
                f"Error: {e}"
            )

    # ======================================================
    # Download & play logic
    # ======================================================

    def download_and_play_file(self, event):
        """
        Triggered by double-clicking a list item.

        Downloads the file and opens it using:
        - VLC audio engine for MP3
        - VLC desktop app for MP4
        - Windows default viewer for images
        """
        selection = self.uploads_listbox.curselection()
        if not selection:
            return

        item_text = self.uploads_listbox.get(selection[0])
        if not item_text.startswith("ID:"):
            return

        try:
            # Extract file ID
            file_id = int(
                item_text.split("ID: ")[1].split(" |")[0]
            )

            # Extract file name
            file_name = item_text.split(
                "File: "
            )[1].split(" |")[0]

        except Exception:
            messagebox.showerror(
                "Error",
                "Could not parse file info."
            )
            return

        # Run download + playback off the UI thread
        def worker():
            try:
                # Download file from backend
                response = requests.get(
                    f"http://127.0.0.1:8000/download/{file_id}"
                )

                if response.status_code != 200:
                    self.safe_messagebox(
                        messagebox.showerror,
                        "Download Failed",
                        response.text
                    )
                    return

                # Get file extension
                ext = os.path.splitext(file_name)[1].lower()

                # Build temp file path
                tmp_path = os.path.join(
                    tempfile.gettempdir(),
                    f"media_{file_id}{ext}"
                )

                # Write file to disk
                with open(tmp_path, "wb") as f:
                    f.write(response.content)

                # -------------------------------
                # Media handling by type
                # -------------------------------

                if ext == ".mp3":
                    # Embedded VLC audio playback
                    if self.vlc_instance:
                        self.vlc_instance.stop()
                        self.vlc_instance.release()

                    instance = vlc.Instance("--no-video", "--quiet")
                    self.vlc_instance = instance.media_player_new(tmp_path)
                    self.vlc_instance.play()

                elif ext == ".mp4":
                    # Launch VLC desktop app for video
                    vlc_path = r"C:\Program Files\VideoLAN\VLC\vlc.exe"
                    subprocess.Popen(
                        [vlc_path, tmp_path],
                        shell=False
                    )

                elif ext in [".jpg", ".jpeg", ".png"]:
                    # Open image using Windows default viewer
                    os.startfile(tmp_path)

                else:
                    self.safe_messagebox(
                        messagebox.showinfo,
                        "Unsupported",
                        f"Cannot open files of type {ext}"
                    )

            except Exception as e:
                self.safe_messagebox(
                    messagebox.showerror,
                    "Error",
                    str(e)
                )

        # Start worker thread
        threading.Thread(
            target=worker,
            daemon=True
        ).start()


# ======================================================
# App entry point
# ======================================================

# Only run when executed directly
if __name__ == "__main__":
    root = tk.Tk()               # Create main Tk window
    app = FileUploaderApp(root)  # Initialize app
    root.mainloop()              # Start event loop

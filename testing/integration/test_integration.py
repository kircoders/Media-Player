import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from pathlib import Path
import sys
import os

# Add root to path
sys.path.append(str(Path(__file__).resolve().parents[2]))

# Import app and models
from api.api import app, Base, Upload

# Set up test DB
TEST_DATABASE_URL = "postgresql+psycopg2://postgres:TimPA%40%23%252025@localhost:5432/files_test"
engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Sets up and tears down the test database schema once per test session
@pytest.fixture(scope="session", autouse=True)
def setup_database():
    """Create the tables in the test DB once per test session."""
    Base.metadata.drop_all(bind=engine)  # Optional: Reset DB before starting
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)  # Optional: Clean up after session

# Provides a fresh database session for each individual test
@pytest.fixture()
def db_session():
    """Provide a fresh database session to each test."""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

# Provides a FastAPI test client for sending test HTTP requests
@pytest.fixture()
def client():
    """Provide a FastAPI test client."""
    return TestClient(app)

# --- Tests ---

# This test uploads a file using the API and then lists all uploads to verify the file appears in the list.
def test_upload_and_list(client):
    response = client.post(
        "/upload/",
        files={"file": ("test.mp3", b"fake bytes", "audio/mpeg")},
        data={"name": "testuser"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["filename"] == "test.mp3"
    assert data["name"] == "testuser"

    response = client.get("/uploads/")
    assert response.status_code == 200
    uploads = response.json()
    assert any(upload["file_name"] == "test.mp3" for upload in uploads)

# This test uploads a file, then downloads it by ID, and checks that the downloaded content matches what was uploaded.
def test_upload_and_download(client):
    test_bytes = b"fake file content for testing"
    file_name = "download_test.mp3"
    name = "test_user"

    response = client.post(
        "/upload/",
        files={"file": (file_name, test_bytes, "audio/mpeg")},
        data={"name": name}
    )
    assert response.status_code == 200

    upload_data = response.json()
    file_id = upload_data["id"]

    response = client.get(f"/download/{file_id}")
    assert response.status_code == 200
    assert response.content == test_bytes
    assert response.headers["Content-Type"] == "application/octet-stream"
    assert response.headers["Content-Disposition"] == f'attachment; filename="{file_name}"'

# INTEGRATION TESTS FOR BACKEND
#
# What these tests do:
# - Use FastAPI's TestClient to simulate real HTTP requests to the API endpoints.
# - Test the full stack: API routing, endpoint logic, database operations, and file handling.
#
# Why we are doing this:
# - Integration tests ensure that all parts of the backend work together as expected.
# - They catch issues that unit tests can't, such as database schema mismatches or endpoint wiring problems.
#
# Why we don't do more here:
# - These tests focus on backend integration; they do not test the frontend (Tkinter) or GUI interactions.
# - Frontend integration testing would require GUI automation tools, which are outside the scope of these tests.

# INTEGRATION TESTS FOR BACKEND
#
# What's "real" and what's not in these tests?
#
# REAL:
# - The database: A real PostgreSQL test database is created and used. Tables are created, data is inserted, and queries are run for real.
# - The FastAPI app logic: Your actual endpoint code, models, and business logic are executed.
# - File bytes: The file bytes you upload and download are real Python bytes objects.
#
# NOT REAL (SIMULATED):
# - The HTTP server: No actual server process (like uvicorn) is started. TestClient simulates HTTP requests in memory.
# - Network traffic: All HTTP requests are handled in memory by TestClient; no real network traffic occurs.
# - The frontend: The Tkinter GUI is not involved or tested here.
#
# In summary:
# - These tests exercise your backend as if it were running for real users, but do so entirely in memory and with a real test database.

# How it flows:
# - TestClient simulates an HTTP request (e.g., POST /upload/).
# - The request is passed in memory to your FastAPI app (not over the network).
# - Your FastAPI app runs the endpoint logic, which writes to the real test database.
# - The response is returned to your test code.
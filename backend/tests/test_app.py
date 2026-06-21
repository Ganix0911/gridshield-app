"""
GridShield Backend - Unit Tests
Tests for API endpoints using Flask test client.
"""

import pytest
import sys
import os
from unittest.mock import patch, MagicMock

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app import app


@pytest.fixture
def client():
    """Create a test client."""
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_health_check(client):
    """Test the health endpoint returns 200."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "healthy"
    assert data["service"] == "gridshield-backend"


def test_metrics_endpoint(client):
    """Test the Prometheus metrics endpoint."""
    response = client.get("/metrics")
    assert response.status_code == 200
    assert b"gridshield_request_total" in response.data


@patch("app.get_db_connection")
def test_get_substations(mock_db, client):
    """Test GET /api/substations returns substation data."""
    # Mock database response
    mock_cursor = MagicMock()
    mock_cursor.fetchall.return_value = [
        {
            "id": 1,
            "name": "Substation Alpha",
            "location": "New Delhi",
            "status": "normal",
            "voltage": 230.5,
            "current_amp": 45.2,
            "temperature": 42.1,
            "timestamp": None,
        }
    ]
    mock_conn = MagicMock()
    mock_conn.cursor.return_value = mock_cursor
    mock_db.return_value = mock_conn

    response = client.get("/api/substations")
    assert response.status_code == 200
    data = response.get_json()
    assert len(data) == 1
    assert data[0]["name"] == "Substation Alpha"


@patch("app.get_db_connection")
def test_get_telemetry(mock_db, client):
    """Test GET /api/telemetry returns telemetry records."""
    mock_cursor = MagicMock()
    mock_cursor.fetchall.return_value = [
        {
            "id": 1,
            "substation_id": 1,
            "substation_name": "Substation Alpha",
            "voltage": 230.5,
            "current_amp": 45.2,
            "temperature": 42.1,
            "status": "normal",
            "timestamp": None,
        }
    ]
    mock_conn = MagicMock()
    mock_conn.cursor.return_value = mock_cursor
    mock_db.return_value = mock_conn

    response = client.get("/api/telemetry?limit=10")
    assert response.status_code == 200
    data = response.get_json()
    assert len(data) == 1


@patch("app.get_db_connection")
def test_simulate_failure(mock_db, client):
    """Test POST /api/simulate-failure."""
    mock_cursor = MagicMock()
    mock_cursor.fetchone.return_value = {"id": 1, "name": "Substation Alpha"}
    mock_conn = MagicMock()
    mock_conn.cursor.return_value = mock_cursor
    mock_db.return_value = mock_conn

    response = client.post("/api/simulate-failure")
    assert response.status_code == 200
    data = response.get_json()
    assert "message" in data
    assert data["type"] == "critical_failure"


@patch("app.get_db_connection")
def test_simulate_outage(mock_db, client):
    """Test POST /api/simulate-outage."""
    mock_cursor = MagicMock()
    mock_cursor.fetchone.return_value = {"id": 1, "name": "Substation Alpha"}
    mock_conn = MagicMock()
    mock_conn.cursor.return_value = mock_cursor
    mock_db.return_value = mock_conn

    response = client.post("/api/simulate-outage")
    assert response.status_code == 200
    data = response.get_json()
    assert "message" in data
    assert data["type"] == "communication_outage"

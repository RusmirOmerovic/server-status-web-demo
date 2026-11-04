import pytest
from fastapi.testclient import TestClient

from app.core import reset_server_store
from app.main import app


client = TestClient(app)

## Fixture to reset the server store before each test
@pytest.fixture(autouse=True)
def reset_server_store_before_test():
    reset_server_store()

## Test cases for the FastAPI application 
def test_root():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "status": "Server Status API running successfully"
    }

## Test case for the GET /servers endpoint
def test_get_servers():
    response = client.get("/servers")

    assert response.status_code == 200

    data = response.json()

    assert "web1" in data
    assert "web2" in data
    assert "db1" in data

    assert data["web1"]["status"] == "offline"

## testing reset demo endpoint
def test_reset_demo():
    client.post(
        "/servers",
        json={
            "server_name": "test99",
            "ip": "192.168.1.99",
            "os": "Ubuntu",
            "role": "Test Server",
        },
    )

    client.post("/servers/web1/toggle")

    response = client.post("/demo/reset")

    assert response.status_code == 200

    servers = response.json()["servers"]

    assert "test99" not in servers

    assert set(servers.keys()) == {"web1", "web2", "db1"}

    assert servers["web1"]["status"] == "offline"
    assert servers["web2"]["status"] == "offline"
    assert servers["db1"]["status"] == "offline"


## POST-Test for the /servers endpoint to create a server
def test_create_server():
    response = client.post(
        "/servers",
        json={
            "server_name": "web3",
            "ip": "192.168.1.30",
            "os": "Ubuntu",
            "role": "Webserver",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["server"]["ip"] == "192.168.1.30"
    assert data["server"]["role"] == "Webserver"
    assert data["server"]["status"] == "offline"


## test case for duplicate server creation
def test_create_duplicate_server():
    response = client.post(
        "/servers",
        json={
            "server_name": "web1",
            "ip": "192.168.1.10",
            "os": "Ubuntu",
            "role": "Webserver",
        },
    )

    assert response.status_code == 409


## testing invalid ip address
def test_create_server_with_invalid_ip():
    response = client.post(
        "/servers",
        json={
            "server_name": "web3",
            "ip": "999.999.1.1",
            "os": "Ubuntu",
            "role": "Webserver",
        },
    )

    assert response.status_code == 422

## test case for the PATCH /servers endpoint to update an existing server
def test_update_server():
    response = client.patch(
        "/servers/web1",
        json={
            "role": "Application Server"
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["server"]["role"] == "Application Server"
    assert data["server"]["status"] == "offline"

## test case for updating a unknown server
def test_update_unknown_server():
    response = client.patch(
        "/servers/unknown",
        json={
            "role": "Application Server"
        },
    )

    assert response.status_code == 404

## test case for updating server with invalid ip address
def test_update_server_with_invalid_ip():
    response = client.patch(
        "/servers/web1",
        json={
            "ip": "999.999.1.1"
        },
    )

    assert response.status_code == 422

## testing toggle the status of a server
def test_toggle_server_status():
    response = client.post("/servers/web1/toggle")

    assert response.status_code == 200

    data = response.json()

    assert data["server"]["status"] == "online"

## testing unknown server toggle status
def test_toggle_unknown_server():
    response = client.post("/servers/unknown/toggle")

    assert response.status_code == 404

## testing delete server
def test_delete_server():
    response = client.delete("/servers/web1")

    assert response.status_code == 200

    servers = client.get("/servers").json()

    assert "web1" not in servers

## testing delete unknown server
def test_delete_unknown_server():
    response = client.delete("/servers/unknown")

    assert response.status_code == 404
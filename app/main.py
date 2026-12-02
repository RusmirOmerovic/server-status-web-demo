from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, field_validator
from ipaddress import IPv4Address, AddressValueError
from fastapi.staticfiles import StaticFiles
from app.core import (
    get_servers, 
    add_server, 
    update_server, 
    toggle_status,
    remove_server,
    reset_server_store,
)

app = FastAPI()

#--------------------------------------------------------------
# Data models for server information - PYDANTIC CLASSES
#--------------------------------------------------------------
# PATCH/Server with validation of inputs
class ServerCreate(BaseModel):
    server_name: str
    ip: str
    os: str
    role: str
    @field_validator("server_name", "os", "role")
    @classmethod
    def validate_non_empty(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Value cannot be empty or whitespace.")

        
        return value

    
    @field_validator("ip")
    @classmethod
    def validate_ip(cls, value: str) -> str:
        try:
            IPv4Address(value)
        except AddressValueError:
            raise ValueError("Invalid IPv4 address.")
        
        return value

    
# PATCH/Server with validation of optional or single inputs
class ServerUpdate(BaseModel):
    ip: str | None = None
    os: str | None = None
    role: str | None = None

    @field_validator("os", "role")
    @classmethod
    def validate_optional_non_empty(cls, value: str | None) -> str | None:
        if value is None:
            return None
    
        value = value.strip()

        if not value:
            raise ValueError("Value cannot be empty or whitespace.")

        return value

    @field_validator("ip")
    @classmethod
    def validate_optional_ip(cls, value: str | None) -> str | None:
        if value is None:
            return None

        try:
            IPv4Address(value)
        except AddressValueError:
            raise ValueError("Invalid IPv4 address.")

        return value
    
# Response model for API health status
class HealthResponse(BaseModel):
    status: str

# Response model for server information
class ServerResponse(BaseModel):
    status: str
    ip: str | None
    os: str | None
    role: str | None

# Response model for successful server operations (create, update, toggle)
class ServerOperationsResponse(BaseModel):
    message: str
    server: ServerResponse  

# Response model for successful server deletion
class ServerDeleteResponse(BaseModel):
    message: str

# Response model for resetting the server store to its initial state
class DemoResetResponse(BaseModel):
    message: str
    servers: dict[str, ServerResponse]

# Response model for error messages
class ErrorResponse(BaseModel):
    detail: str
#----------------FASTAPI-----------------------

# Startpoint for the FastAPI application
@app.get("/", response_model=HealthResponse)
def root():
    return {"status": "Server Status API running successfully"}


# ENDPOINTS FastAPI for server management
# GET endpoint to retrieve the server status
@app.get("/servers", response_model=dict[str, ServerResponse])
def read_servers():
    return get_servers()

# POST endpoint to create a new server
@app.post("/servers", status_code=201, response_model=ServerOperationsResponse, 
          responses={409: {"model": ErrorResponse, "description": "Server already exists"}})
def create_server(server: ServerCreate):
    created = add_server(
        server.server_name,
        server.ip,
        server.os,
        server.role,
    )

    if not created:
        raise HTTPException(
            status_code=409,
            detail=f"Server '{server.server_name}' already exists.",
        )

    return {
        "message": f"Server '{server.server_name}' created successfully.",
        "server": get_servers()[server.server_name]
    }

# PATCH endpoint to update an existing server
@app.patch("/servers/{server_name}", response_model=ServerOperationsResponse,
           responses={404: {"model": ErrorResponse, "description": "Server not found"}})
def patch_server(server_name: str, server: ServerUpdate):
    updated = update_server(
        server_name,
        ip=server.ip,
        os=server.os,
        role=server.role,
    )

    if not updated:
        raise HTTPException(
            status_code=404,
            detail=f"Server '{server_name}' not found.",
        )

    return {
        "message": f"Server '{server_name}' updated successfully.",
        "server": get_servers()[server_name]
    }

# POST endpoint to toggle the status of a server
@app.post("/servers/{server_name}/toggle", response_model=ServerOperationsResponse, 
          responses={404: {"model": ErrorResponse, "description": "Server not found"}})
def toggle_server_status(server_name: str):
    toggled = toggle_status(server_name)

    if not toggled:
        raise HTTPException(
            status_code=404,
            detail=f"Server '{server_name}' not found.",
        )

    return {
        "message": f"Server '{server_name}' status toggled successfully.",
        "server": get_servers()[server_name]
    }

# DELETE endpoint to remove a server
@app.delete("/servers/{server_name}", response_model=ServerDeleteResponse,
            responses={404: {"model": ErrorResponse, "description": "Server not found"}})
def delete_server(server_name: str):
    removed = remove_server(server_name)

    if not removed:
        raise HTTPException(
            status_code=404,
            detail=f"Server '{server_name}' not found."
        )

    return {
        "message": f"Server '{server_name}' deleted successfully."
    }

# DEMO-RESET endpoint to reset the server store to its initial state
@app.post("/demo/reset", response_model=DemoResetResponse)
def reset_demo():
    servers = reset_server_store()

    return {
        "message": "Demo state reset successfully.",
        "servers": servers,
    }

# Mount the frontend static files for the demo
app.mount(
    "/demo",
    StaticFiles(directory="frontend", html=True),
    name="demo",
)
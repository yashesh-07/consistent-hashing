import os
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

# This is our "database" for this specific node
data_store = {}

# Get configuration from environment variables (defined in docker-compose)
NODE_NAME = os.getenv("NODE_NAME", "Unknown_Node")
PORT = os.getenv("PORT", "8000")

# Define a schema for the incoming data
class Item(BaseModel):
    value: str

@app.get("/")
def read_root():
    return {"message": f"Hello from {NODE_NAME}", "storage_size": len(data_store)}

@app.get("/info")
def get_info():
    """Returns metadata about this node."""
    return {
        "node_name": NODE_NAME,
        "port": PORT,
        "total_keys": len(data_store),
        "keys": list(data_store.keys())
    }

@app.get("/get/{key}")
def get_value(key: str):
    """
    Retrieves a value from the local dictionary.
    YOUR TASK: 
    1. Check if key exists in data_store.
    2. Return the value if found, else return an error message.
    """
    if key in data_store:
        return {"key": key, "value": data_store[key], "node": NODE_NAME}
    return {"error": "Key not found", "node": NODE_NAME}

@app.post("/set/{key}")
def set_value(key: str, item: Item):
    """
    Saves a value into the local dictionary.
    YOUR TASK:
    1. Store the value in data_store[key].
    2. Return a success message including which node saved it.
    """
    data_store[key] = item.value
    return {
        "status": "success",
        "node": NODE_NAME,
        "message": f"Key '{key}' stored successfully."
    }
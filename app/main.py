import os
import requests
from fastapi import FastAPI, HTTPException
from app.hasher import ConsistentHashRing
from pydantic import BaseModel

app = FastAPI()

# 1. Load configuration
NODE_STR = os.getenv("NODE_LIST", "")
V_NODES = int(os.getenv("VIRTUAL_NODES", "100"))

# 2. Parse the NODE_STR into a list and initialize the Ring
# Hint: nodes = NODE_STR.split(",")
node_list = NODE_STR.split(",")
ring = ConsistentHashRing(nodes=node_list, v_nodes=V_NODES)

class Item(BaseModel):
    value: str

@app.post("/proxy-set/{key}")
def proxy_set(key: str, item: Item):
    node_address = ring.get_node(key)
    try:
        # We use .json() to pass the actual data back to the user
        res = requests.post(f"http://{node_address}/set/{key}", json={"value": item.value})
        return res.json() 
    except requests.exceptions.ConnectionError:
        raise HTTPException(status_code=503, detail=f"Node {node_address} is unreachable")

@app.get("/proxy-get/{key}")
def proxy_get(key: str):
    node_address = ring.get_node(key)
    try:
        res = requests.get(f"http://{node_address}/get/{key}")
        return res.json()
    except requests.exceptions.ConnectionError:
        raise HTTPException(status_code=503, detail=f"Node {node_address} is unreachable")

@app.get("/cluster-info")
def cluster_info():
    # Helpful for debugging: see how many virtual nodes are mapped
    return {
        "ring_size": len(ring.ring),
        "nodes_configured": node_list
    }
# Consistent Hashing Implementation

A distributed key-value store simulation built internally using **FastAPI** to demonstrate how **Consistent Hashing** routing systems work in modern distributed databases (like Cassandra, DynamoDB, or Redis Cluster).

## High-Level Design (HLD)

### Architecture Overview

The system runs on a **Coordinator-Worker** model. The `coordinator` node receives all incoming client requests, runs the keys through a hashing algorithm to determine the correct target partition, and seamlessly forwards the read or write request down to the chosen `storage_node`.

```mermaid
flowchart TD
    Client((Client)) -->|GET / SET Key| Coordinator[Coordinator Router<br/>Port: 8000]
    
    subgraph Hash Ring Logic
        Coordinator --> Hasher(Consistent Hash Ring<br/>MD5 + Bisection Map)
    end
    
    Hasher -.->|Resolved Address| Coordinator
    
    Coordinator -->|Proxy SET/GET| N1[(Storage Node 1<br/>Port: 8001)]
    Coordinator -->|Proxy SET/GET| N2[(Storage Node 2<br/>Port: 8002)]
    Coordinator -->|Proxy SET/GET| N3[(Storage Node 3<br/>Port: 8003)]
```

### Components Details

1. **Coordinator (`app/main.py`)**:
   - Acts as your API Gateway and Load Balancer.
   - Loads the active node list from environment configuration on startup.
   - Intercepts requests, uses the Hasher module to pinpoint the correct node, and uses Python `requests` to silently proxy the request payload downstream, abstracting the backend distributed complexity from the end-user.

2. **The Consistent Hash Ring (`app/hasher.py`)**:
   - Creates a circular logical ring boundary using an `MD5` hashing algorithm.
   - Resolves the classic "re-hashing problem" that plagues standard modulo arithmetic:
     - Implements **Virtual Nodes (vNodes)**: Instead of mapping 1 physical node to precisely 1 point on the hash ring, it injects hundreds of dummy nodes per physical node (e.g., `node1:0`, `node1:1`). This ensures an even, statistical distribution of data.
   - **Routing Algorithm**: Running `bisect_left` on a pre-sorted array of these hashed integers, finding the stored key's immediate "clockwise" neighbor, and mapping it back to the true physical instance.

3. **Storage Nodes (`nodes/storage_node.py`)**:
   - Represent physical/isolated database server shards.
   - Run simple, fast, in-memory Python dictionaries `data_store = {}`.
   - Hold actual data payload and expose raw `/set` and `/get` APIs exclusively for the coordinator logic to interact with.

4. **Docker Runtime (`docker-compose.yml`)**:
   - Bootstraps the entire cluster simultaneously in an isolated network overlay.
   - Easily manages the injection of Environment Variables (e.g., giving `node1` the name `Node_1`).

## Quick Start & Testing

### 1. Boot up the Cluster
Using Docker Compose, you can start the coordinator and the 3 simulated storage backend nodes seamlessly:
```bash
docker-compose up --build -d
```

### 2. Check Cluster Metadata
See how the virtual nodes are configured across your active servers:
```bash
curl http://localhost:8000/cluster-info
```

### 3. Store Data (SET)
Save different pairs of data through the coordinator boundary. You will dynamically see which sub-node backend takes ownership of that specific key string!
```bash
# Save a key "user_3" with value "Alice"
curl -X POST http://localhost:8000/proxy-set/user_3 \
     -H "Content-Type: application/json" \
     -d '{"value": "Alice"}'
     
# Save a key "yashesh" with value "Developer"
curl -X POST http://localhost:8000/proxy-set/yashesh \
     -H "Content-Type: application/json" \
     -d '{"value": "Developer"}'
```

### 4. Fetch Data (GET)
When you request a stored key, the Coordinator strictly re-evaluates the hashing algorithm constraint and automatically pulls from the *only* node possessing that key.
```bash
curl http://localhost:8000/proxy-get/yashesh
```
*Output will cleanly show the source:*
```json
{"key": "yashesh", "value": "Developer", "node": "Node_2"}
```
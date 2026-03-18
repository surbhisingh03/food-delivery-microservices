# Food Delivery Microservices (Client-Side Service Discovery with Consul)

This project demonstrates **Service Registry Architecture** with **client-side discovery** using **Consul**.

Scenario: **Food Delivery App**

- **restaurant_service** = service provider (runs 2 instances)
- **order_service** = client (discovers instances via Consul, randomly picks one, calls it directly)
- **Consul** = service registry

---

## ASCII Architecture Diagram (Client-Side Discovery)

```
                 +----------------------+
                 |        Consul         |
                 |   (Service Registry)  |
                 |   http://localhost:8500
                 +----------+-----------+
                            ^
          (1) register/deregister |
                            |
       +--------------------+--------------------+
       |                                         |
+------+----------------+            +-----------+-------------+
| restaurant_service    |            | restaurant_service      |
| instance A            |            | instance B              |
| host=127.0.0.1        |            | host=127.0.0.1          |
| port=8001             |            | port=8002               |
+-----------------------+            +-------------------------+

                   (2) query healthy instances
                            |
                            v
                 +----------+-----------+
                 |       order_service  |
                 |  port=8003 (client)  |
                 +----------+-----------+
                            |
                (3) pick one instance (random)
                            |
                (4) direct HTTP call to /menu
                            v
              http://127.0.0.1:8001/menu  OR  :8002/menu
```

---

## Folder Structure

```
food-delivery-microservices/
  README.md
  restaurant_service/
    requirements.txt
    main.py
    config.py
    consul_registry.py
    consul_discovery.py
  order_service/
    requirements.txt
    main.py
    config.py
    consul_discovery.py
    consul_registry.py
```

---

## What This Demonstrates (Brief)

- **Service registry**: providers (restaurant instances) register themselves in Consul.
- **Discovery**: the client (order service) queries Consul to get *healthy* instances.
- **Client-side discovery**: the client chooses the instance (here: `random.choice`) and calls it directly.
- **Failure handling**: stop one restaurant instance → Consul health check removes it → order service automatically uses the remaining healthy instance; stop all → order service returns an error.

---

## Prerequisites

- Python **3.11+**
- Docker (for Consul)

---

## 1) Start Consul (Registry)

Run:

```bash
docker run -d -p 8500:8500 --name consul consul agent -dev -client=0.0.0.0
```

Consul UI:

- `http://localhost:8500`

---

## 2) Setup Python Dependencies

In one terminal:

```bash
cd "restaurant_service"
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

In another terminal:

```bash
cd "order_service"
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## 3) Run the Restaurant Service (TWO Instances)

### Instance 1 (port 8001)

```bash
cd "restaurant_service"
source .venv/bin/activate
export SERVICE_NAME="RESTAURANT-SERVICE"
export SERVICE_HOST="127.0.0.1"
export SERVICE_PORT="8001"
export CONSUL_HOST="127.0.0.1"
export CONSUL_PORT="8500"
python -m uvicorn main:app --host 127.0.0.1 --port 8001
```

### Instance 2 (port 8002)

```bash
cd "restaurant_service"
source .venv/bin/activate
export SERVICE_NAME="RESTAURANT-SERVICE"
export SERVICE_HOST="127.0.0.1"
export SERVICE_PORT="8002"
export CONSUL_HOST="127.0.0.1"
export CONSUL_PORT="8500"
python -m uvicorn main:app --host 127.0.0.1 --port 8002
```

Notes:
- Each instance generates its own `INSTANCE_ID` automatically (UUID) if you don’t set it.
- Each instance registers with Consul on startup and deregisters on shutdown.

---

## 4) Run the Order Service (Client) on port 8003

```bash
cd "order_service"
source .venv/bin/activate
export SERVICE_NAME="ORDER-SERVICE"
export SERVICE_HOST="127.0.0.1"
export SERVICE_PORT="8003"
export CONSUL_HOST="127.0.0.1"
export CONSUL_PORT="8500"
export RESTAURANT_SERVICE_NAME="RESTAURANT-SERVICE"
export MAX_RETRIES="2"
python -m uvicorn main:app --host 127.0.0.1 --port 8003
```

---

## 5) Test with curl

### Restaurant direct (optional)

```bash
curl http://127.0.0.1:8001/menu
curl http://127.0.0.1:8002/menu
```

### Place an order (client-side discovery + random selection)

Run multiple times:

```bash
curl http://127.0.0.1:8003/place-order
curl http://127.0.0.1:8003/place-order
curl http://127.0.0.1:8003/place-order
```

You should see `selected_instance.port` vary between **8001** and **8002** over multiple calls.

---

## Failure Test Scenario (Required Demo)

1. Start Consul
2. Start restaurant instance on **8001**
3. Start restaurant instance on **8002**
4. Start order_service on **8003**
5. Call `/place-order` multiple times → should hit different ports (random)
6. Stop instance **8002** (Ctrl+C in that terminal)
7. Call `/place-order` again → should still work using **8001**
8. Stop instance **8001** too
9. Call `/place-order` → should return error: **No restaurant service available**

---

## Sample Outputs

### Success response (example)

```json
{
  "order_id": "b2d5eac1-2e98-4c62-8d6c-4b0f6d5cc1f3",
  "status": "PLACED",
  "selected_instance": {
    "instance_id": "RESTAURANT-SERVICE-5b9c1e5d-7b2b-4a62-8cb4-3b6cfef09e8c",
    "port": 8002
  },
  "restaurant_response": {
    "service": "RESTAURANT-SERVICE",
    "instance_id": "5b9c1e5d-7b2b-4a62-8cb4-3b6cfef09e8c",
    "port": 8002,
    "items": [
      "Pizza",
      "Burger",
      "Pasta"
    ]
  }
}
```

### Failure response (no providers running)

```json
{
  "error": "No restaurant service available"
}
```

---

## What to Look For in Logs (Bonus)

In `order_service` logs, you should see lines like:

```
Calling instance on port 8001 (RESTAURANT-SERVICE-...)
Calling instance on port 8002 (RESTAURANT-SERVICE-...)
```

In restaurant instance logs:

```
[request] /menu handled by instance_id=... on port=8001
[request] /menu handled by instance_id=... on port=8002
```


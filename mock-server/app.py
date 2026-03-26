import json
import os
from flask import Flask, jsonify, request

# Like @SpringBootApplication — creates the app
app = Flask(__name__)

# ---------- Load data from JSON file (runs once at startup) ----------
# In Spring Boot you'd use @PostConstruct or load via a Repository
# Here we just read the file into memory when the app starts
DATA_FILE = os.path.join(os.path.dirname(__file__), "data", "customers.json")

with open(DATA_FILE, "r") as f:
    customers = json.load(f)   # customers is now a Python list of dicts


# ---------- ENDPOINT 1: GET /api/health ----------
# Like @GetMapping("/api/health") in a @RestController
@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


# ---------- ENDPOINT 2: GET /api/customers (with pagination) ----------
@app.route("/api/customers", methods=["GET"])
def get_customers():
    # request.args = query params, like @RequestParam in Spring
    page  = int(request.args.get("page",  1))    # default page=1
    limit = int(request.args.get("limit", 10))   # default limit=10

    # Calculate slice — same math as Spring's Pageable
    start = (page - 1) * limit
    end   = start + limit

    paginated = customers[start:end]   # Python list slicing

    # jsonify = like ResponseEntity.ok(body) — converts dict → JSON response
    return jsonify({
        "data":  paginated,
        "total": len(customers),
        "page":  page,
        "limit": limit
    })


# ---------- ENDPOINT 3: GET /api/customers/{id} ----------
# {customer_id} in the URL — like @PathVariable in Spring
@app.route("/api/customers/<customer_id>", methods=["GET"])
def get_customer(customer_id):
    # Search the list for a matching customer_id
    # In Spring you'd call repository.findById(id)
    customer = next(
        (c for c in customers if c["customer_id"] == customer_id),
        None   # default if not found
    )

    if customer is None:
        # Like ResponseEntity.notFound().build()
        return jsonify({"error": "Customer not found"}), 404

    return jsonify(customer)


# ---------- Start the server ----------
# Like SpringApplication.run() — boots the server
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

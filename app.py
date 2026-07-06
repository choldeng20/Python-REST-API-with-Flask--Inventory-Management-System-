import os
from flask import Flask, jsonify, request, abort
import requests

app = Flask(__name__)

# Simulated inventory storage with example OpenFoodFacts-like products.
inventory = [
    {
        "id": 1,
        "barcode": "3017620422003",
        "product_name": "Organic Almond Milk",
        "brand": "Silk",
        "category": "Beverages",
        "quantity": 20,
        "price": 3.99,
        "external_details": {
            "ingredients_text": "Filtered water, almonds, cane sugar, sea salt, gellan gum",
            "nutrition_grade": "B",
            "countries": "United States"
        }
    },
    {
        "id": 2,
        "barcode": "5000159484695",
        "product_name": "Whole Wheat Bread",
        "brand": "Nature's Own",
        "category": "Bakery",
        "quantity": 35,
        "price": 2.49,
        "external_details": {
            "ingredients_text": "Whole wheat flour, water, yeast, salt, sugar",
            "nutrition_grade": "A",
            "countries": "United Kingdom"
        }
    }
]

NEXT_ID = 3

OPENFOODFACTS_BASE = "https://world.openfoodfacts.org"


def find_item(item_id):
    return next((item for item in inventory if item["id"] == item_id), None)


def fetch_external_product(barcode=None, name=None):
    """Fetch product data from OpenFoodFacts by barcode or product name."""
    if not barcode and not name:
        return None

    try:
        if barcode:
            url = f"{OPENFOODFACTS_BASE}/api/v0/product/{barcode}.json"
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            data = response.json()
            if data.get("status") == 1:
                return data["product"]
            return None

        search_url = f"{OPENFOODFACTS_BASE}/cgi/search.pl"
        params = {
            "search_terms": name,
            "search_simple": 1,
            "action": "process",
            "json": 1,
            "page_size": 1
        }
        response = requests.get(search_url, params=params, timeout=5)
        response.raise_for_status()
        results = response.json().get("products", [])
        return results[0] if results else None

    except requests.RequestException:
        return None


@app.route("/inventory", methods=["GET"])
def get_inventory():
    return jsonify({"inventory": inventory})


@app.route("/inventory/<int:item_id>", methods=["GET"])
def get_inventory_item(item_id):
    item = find_item(item_id)
    if item is None:
        abort(404, description="Inventory item not found")
    return jsonify(item)


@app.route("/inventory", methods=["POST"])
def add_inventory_item():
    global NEXT_ID
    data = request.get_json(force=True, silent=True)
    if not data:
        abort(400, description="JSON body is required")

    required = ["product_name", "barcode", "quantity", "price"]
    for field in required:
        if field not in data:
            abort(400, description=f"{field} is required")

    item = {
        "id": NEXT_ID,
        "barcode": str(data["barcode"]),
        "product_name": data["product_name"],
        "brand": data.get("brand", "Unknown"),
        "category": data.get("category", "Uncategorized"),
        "quantity": int(data["quantity"]),
        "price": float(data["price"]),
        "external_details": None
    }

    external_data = fetch_external_product(barcode=item["barcode"], name=item["product_name"])
    if external_data:
        item["external_details"] = {
            "ingredients_text": external_data.get("ingredients_text", "N/A"),
            "nutrition_grade": external_data.get("nutrition_grades", "N/A"),
            "countries": external_data.get("countries", "N/A")
        }

    inventory.append(item)
    NEXT_ID += 1
    return jsonify(item), 201


@app.route("/inventory/<int:item_id>", methods=["PATCH"])
def update_inventory_item(item_id):
    item = find_item(item_id)
    if item is None:
        abort(404, description="Inventory item not found")

    data = request.get_json(force=True, silent=True)
    if not data:
        abort(400, description="JSON body is required")

    if "product_name" in data:
        item["product_name"] = data["product_name"]
    if "barcode" in data:
        item["barcode"] = str(data["barcode"])
    if "brand" in data:
        item["brand"] = data["brand"]
    if "category" in data:
        item["category"] = data["category"]
    if "quantity" in data:
        item["quantity"] = int(data["quantity"])
    if "price" in data:
        item["price"] = float(data["price"])

    if data.get("refresh_external", False):
        external_data = fetch_external_product(barcode=item["barcode"], name=item["product_name"])
        if external_data:
            item["external_details"] = {
                "ingredients_text": external_data.get("ingredients_text", "N/A"),
                "nutrition_grade": external_data.get("nutrition_grades", "N/A"),
                "countries": external_data.get("countries", "N/A")
            }

    return jsonify(item)


@app.route("/inventory/<int:item_id>", methods=["DELETE"])
def delete_inventory_item(item_id):
    item = find_item(item_id)
    if item is None:
        abort(404, description="Inventory item not found")
    inventory.remove(item)
    return jsonify({"message": "Item deleted"})


@app.route("/inventory/search", methods=["GET"])
def search_inventory():
    query = request.args.get("q", "").strip().lower()
    if not query:
        return jsonify({"inventory": inventory})
    matches = [item for item in inventory if query in item["product_name"].lower() or query in item["brand"].lower()]
    return jsonify({"inventory": matches})


if __name__ == "__main__":
    debug_mode = os.environ.get("FLASK_DEBUG", "1") == "1"
    app.run(host="127.0.0.1", port=5000, debug=debug_mode)

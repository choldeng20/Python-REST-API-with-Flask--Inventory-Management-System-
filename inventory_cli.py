import argparse
import json
import sys
from typing import Optional

import requests

API_BASE = "http://127.0.0.1:5000"


def request_json(method: str, path: str, payload: Optional[dict] = None):
    url = f"{API_BASE}{path}"
    try:
        if method == "GET":
            response = requests.get(url, timeout=5, params=payload)
        else:
            response = requests.request(method, url, timeout=5, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        print(f"Request failed: {exc}")
        return None


def add_item(args):
    payload = {
        "product_name": args.product_name,
        "barcode": args.barcode,
        "quantity": args.quantity,
        "price": args.price,
        "brand": args.brand,
        "category": args.category
    }
    result = request_json("POST", "/inventory", payload)
    if result:
        print("Item added:")
        print(json.dumps(result, indent=2))


def list_items(_args):
    result = request_json("GET", "/inventory")
    if result is not None:
        print("Inventory list:")
        print(json.dumps(result["inventory"], indent=2))


def view_item(args):
    result = request_json("GET", f"/inventory/{args.id}")
    if result is not None:
        print(json.dumps(result, indent=2))


def update_item(args):
    payload = {}
    if args.product_name:
        payload["product_name"] = args.product_name
    if args.barcode:
        payload["barcode"] = args.barcode
    if args.brand:
        payload["brand"] = args.brand
    if args.category:
        payload["category"] = args.category
    if args.quantity is not None:
        payload["quantity"] = args.quantity
    if args.price is not None:
        payload["price"] = args.price
    if args.refresh_external:
        payload["refresh_external"] = True

    if not payload:
        print("No update fields provided.")
        return

    result = request_json("PATCH", f"/inventory/{args.id}", payload)
    if result is not None:
        print("Item updated:")
        print(json.dumps(result, indent=2))


def delete_item(args):
    result = request_json("DELETE", f"/inventory/{args.id}")
    if result is not None:
        print(result.get("message", "Deleted."))


def fetch_external(args):
    if args.barcode:
        url = f"https://world.openfoodfacts.org/api/v0/product/{args.barcode}.json"
    elif args.product_name:
        url = "https://world.openfoodfacts.org/cgi/search.pl"
    else:
        print("Provide either --barcode or --product-name for external lookup.")
        return

    try:
        if args.product_name:
            params = {
                "search_terms": args.product_name,
                "search_simple": 1,
                "action": "process",
                "json": 1,
                "page_size": 1
            }
            response = requests.get(url, params=params, timeout=5)
        else:
            response = requests.get(url, timeout=5)

        response.raise_for_status()
        data = response.json()
        print(json.dumps(data, indent=2))
    except requests.RequestException as exc:
        print(f"External lookup failed: {exc}")


def parse_args():
    parser = argparse.ArgumentParser(description="Inventory management CLI for the Flask API")
    subparsers = parser.add_subparsers(title="commands", dest="command")

    add_parser = subparsers.add_parser("add", help="Add a new inventory item")
    add_parser.add_argument("--product-name", required=True)
    add_parser.add_argument("--barcode", required=True)
    add_parser.add_argument("--quantity", type=int, required=True)
    add_parser.add_argument("--price", type=float, required=True)
    add_parser.add_argument("--brand", default="Unknown")
    add_parser.add_argument("--category", default="Uncategorized")
    add_parser.set_defaults(func=add_item)

    list_parser = subparsers.add_parser("list", help="List all inventory items")
    list_parser.set_defaults(func=list_items)

    view_parser = subparsers.add_parser("view", help="View a single inventory item")
    view_parser.add_argument("id", type=int, help="Inventory item id")
    view_parser.set_defaults(func=view_item)

    update_parser = subparsers.add_parser("update", help="Update an inventory item")
    update_parser.add_argument("id", type=int)
    update_parser.add_argument("--product-name")
    update_parser.add_argument("--barcode")
    update_parser.add_argument("--brand")
    update_parser.add_argument("--category")
    update_parser.add_argument("--quantity", type=int)
    update_parser.add_argument("--price", type=float)
    update_parser.add_argument("--refresh-external", action="store_true")
    update_parser.set_defaults(func=update_item)

    delete_parser = subparsers.add_parser("delete", help="Delete an inventory item")
    delete_parser.add_argument("id", type=int)
    delete_parser.set_defaults(func=delete_item)

    fetch_parser = subparsers.add_parser("fetch-external", help="Fetch product details from OpenFoodFacts")
    fetch_parser.add_argument("--barcode")
    fetch_parser.add_argument("--product-name")
    fetch_parser.set_defaults(func=fetch_external)

    return parser.parse_args()


def main():
    args = parse_args()
    if not hasattr(args, "func"):
        print("Available commands: add, list, view, update, delete, fetch-external")
        return
    args.func(args)


if __name__ == "__main__":
    main()

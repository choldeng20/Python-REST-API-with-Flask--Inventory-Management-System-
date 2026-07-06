import copy
import json
import pytest

import app as app_module


@pytest.fixture(autouse=True)
def reset_inventory(monkeypatch):
    initial_inventory = [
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
    monkeypatch.setattr(app_module, "inventory", copy.deepcopy(initial_inventory))
    monkeypatch.setattr(app_module, "NEXT_ID", 3)
    yield


@pytest.fixture
def client():
    app_module.app.testing = True
    with app_module.app.test_client() as client:
        yield client


def test_get_inventory(client):
    response = client.get("/inventory")
    assert response.status_code == 200
    data = response.get_json()
    assert "inventory" in data
    assert isinstance(data["inventory"], list)


def test_get_inventory_item(client):
    item_id = app_module.inventory[0]["id"]
    response = client.get(f"/inventory/{item_id}")
    assert response.status_code == 200
    data = response.get_json()
    assert data["id"] == item_id


def test_add_inventory_item(client, monkeypatch):
    def fake_fetch(barcode=None, name=None):
        return {
            "ingredients_text": "Water, oats, sugar",
            "nutrition_grades": "A",
            "countries": "United States"
        }

    monkeypatch.setattr("app.fetch_external_product", fake_fetch)
    payload = {
        "product_name": "Oat Milk",
        "barcode": "0123456789012",
        "quantity": 10,
        "price": 4.5,
        "brand": "Oatly",
        "category": "Beverages"
    }
    response = client.post("/inventory", data=json.dumps(payload), content_type="application/json")
    assert response.status_code == 201
    data = response.get_json()
    assert data["product_name"] == "Oat Milk"
    assert data["external_details"]["nutrition_grade"] == "A"


def test_update_inventory_item(client):
    item_id = app_module.inventory[0]["id"]
    payload = {"price": 5.49, "quantity": 25}
    response = client.patch(f"/inventory/{item_id}", data=json.dumps(payload), content_type="application/json")
    assert response.status_code == 200
    data = response.get_json()
    assert data["price"] == 5.49
    assert data["quantity"] == 25


def test_delete_inventory_item(client):
    new_item = {
        "id": 999,
        "barcode": "0000000000000",
        "product_name": "Test Product",
        "brand": "Test Brand",
        "category": "Test",
        "quantity": 1,
        "price": 1.99,
        "external_details": None
    }
    app_module.inventory.append(new_item)
    response = client.delete(f"/inventory/{new_item['id']}")
    assert response.status_code == 200
    assert all(item["id"] != 999 for item in app_module.inventory)

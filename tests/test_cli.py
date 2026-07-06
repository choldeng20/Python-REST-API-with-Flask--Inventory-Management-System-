import sys
from unittest.mock import patch

import pytest

import inventory_cli


@pytest.fixture(autouse=True)
def patch_print(monkeypatch):
    monkeypatch.setattr("builtins.print", lambda *args, **kwargs: None)


def run_cli_command(args):
    with patch.object(sys, "argv", ["inventory_cli.py"] + args):
        inventory_cli.main()


@patch("inventory_cli.request_json")
def test_cli_add_item(mock_request):
    mock_request.return_value = {"id": 3, "product_name": "Oat Milk"}
    run_cli_command(["add", "--product-name", "Oat Milk", "--barcode", "0123456789012", "--quantity", "10", "--price", "4.5"])
    mock_request.assert_called_once()


@patch("inventory_cli.request_json")
def test_cli_list_items(mock_request):
    mock_request.return_value = {"inventory": []}
    run_cli_command(["list"])
    mock_request.assert_called_once_with("GET", "/inventory")


@patch("inventory_cli.request_json")
def test_cli_view_item(mock_request):
    mock_request.return_value = {"id": 1, "product_name": "Organic Almond Milk"}
    run_cli_command(["view", "1"])
    mock_request.assert_called_once_with("GET", "/inventory/1")


@patch("inventory_cli.request_json")
def test_cli_update_item(mock_request):
    mock_request.return_value = {"id": 1, "price": 5.49}
    run_cli_command(["update", "1", "--price", "5.49"])
    mock_request.assert_called_once_with("PATCH", "/inventory/1", {"price": 5.49})


@patch("inventory_cli.request_json")
def test_cli_delete_item(mock_request):
    mock_request.return_value = {"message": "Item deleted"}
    run_cli_command(["delete", "1"])
    mock_request.assert_called_once_with("DELETE", "/inventory/1")


@patch("inventory_cli.requests.get")
def test_cli_fetch_external_by_barcode(mock_get):
    mock_get.return_value.status_code = 200
    mock_get.return_value.json.return_value = {"status": 1, "product": {"product_name": "Oat Milk"}}
    run_cli_command(["fetch-external", "--barcode", "0123456789012"])
    mock_get.assert_called_once()

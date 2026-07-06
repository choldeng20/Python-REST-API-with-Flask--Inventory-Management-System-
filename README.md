# Inventory Management System

A small Flask-based inventory management API with a CLI interface and external product enrichment using the OpenFoodFacts API.

## Features

- RESTful Flask API for inventory CRUD operations
- In-memory storage using a Python list for quick prototyping
- OpenFoodFacts integration to pull product details by barcode or name
- CLI tool to add, view, update, delete, and fetch external product data
- Unit tests for API endpoints, CLI commands, and external API interactions

## Installation

1. Create and activate a Python virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Running the API

Start the Flask server:

```bash
python app.py
```

The API runs at `http://127.0.0.1:5000`.

## API Endpoints

- `GET /inventory` - fetch all inventory items
- `GET /inventory/<id>` - fetch a single inventory item
- `POST /inventory` - add a new inventory item
- `PATCH /inventory/<id>` - update an inventory item
- `DELETE /inventory/<id>` - remove an inventory item
- `GET /inventory/search?q=<term>` - search inventory by product name or brand

## CLI Usage

Use the CLI tool to manage inventory from the terminal.

### Add a new item

```bash
python inventory_cli.py add   --product-name "Organic Almond Milk"   --barcode 3017620422003   --quantity 12   --price 3.99   --brand Silk   --category Beverages
```

### List inventory

```bash
python inventory_cli.py list
```

### View one item

```bash
python inventory_cli.py view 1
```

### Update an item

```bash
python inventory_cli.py update 1 --price 4.29 --quantity 18
```

### Delete an item

```bash
python inventory_cli.py delete 1
```

### Fetch external product details

```bash
python inventory_cli.py fetch-external --barcode 3017620422003
```

## Testing

Run unit tests with pytest:

```bash
pytest
```

## Notes

- Inventory storage is simulated with an in-memory list.
- External API failures are handled gracefully and do not block inventory operations.
- Refresh external data with `PATCH /inventory/<id>` and `"refresh_external": true`.

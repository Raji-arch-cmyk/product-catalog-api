
from flask import Flask, jsonify, request
import json
import os

app = Flask(__name__)

# Get the path of products.json
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PRODUCTS_FILE = os.path.join(BASE_DIR, "products.json")


# Function to load products from JSON file
def load_products():
    with open(PRODUCTS_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


# GET /api/products
# GET /api/products?in_stock=true
@app.route("/api/products", methods=["GET"])
def get_products():
    products = load_products()

    # Get the in_stock query parameter
    in_stock = request.args.get("in_stock")

    if in_stock is not None:
        if in_stock.lower() not in ["true", "false"]:
            return jsonify({
                "error": "Invalid in_stock value. Use true or false."
            }), 400

        filter_value = in_stock.lower() == "true"

        products = [
            product for product in products
            if product["in_stock"] == filter_value
        ]

    return jsonify(products), 200


# GET /api/products/<id>
@app.route("/api/products/<int:product_id>", methods=["GET"])
def get_product(product_id):
    products = load_products()

    for product in products:
        if product["id"] == product_id:
            return jsonify(product), 200

    return jsonify({
        "error": "Product not found",
        "product_id": product_id
    }), 404


if __name__ == "__main__":
    app.run(debug=True)

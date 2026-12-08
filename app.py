
from flask import Flask, jsonify, request
import json
import os
import joblib

app = Flask(__name__)

# JSON file location
DATA_FILE = "products.json"

# Load the trained category model once when the app starts
MODEL_FILE = "category_model.joblib"
category_model = None

if os.path.exists(MODEL_FILE):
    category_model = joblib.load(MODEL_FILE)


# Load products from JSON file
def load_products():
    if not os.path.exists(DATA_FILE):
        return []

    with open(DATA_FILE, "r") as file:
        return json.load(file)


# Save products to JSON file
def save_products(products):
    with open(DATA_FILE, "w") as file:
        json.dump(products, file, indent=4)


# Validate incoming product data
def validate_product(data):
    errors = {}

    if not isinstance(data, dict):
        return {"body": "Request body must be a JSON object."}

    # Validate name
    name = data.get("name")

    if not isinstance(name, str):
        errors["name"] = "Name is required and must be a string."
    elif len(name.strip()) < 3 or len(name.strip()) > 100:
        errors["name"] = "Name must be between 3 and 100 characters."

    # Validate price
    price = data.get("price")

    if isinstance(price, bool) or not isinstance(price, (int, float)):
        errors["price"] = "Price must be a number greater than 0."
    elif price <= 0:
        errors["price"] = "Price must be a number greater than 0."

    # Validate in_stock
    in_stock = data.get("in_stock")

    if not isinstance(in_stock, bool):
        errors["in_stock"] = "In_stock must be a boolean."

    # Validate tags
    tags = data.get("tags")

    if not isinstance(tags, list):
        errors["tags"] = "Tags must be an array of strings."
    elif not all(isinstance(tag, str) for tag in tags):
        errors["tags"] = "All tags must be strings."

    return errors


# GET all products
@app.route("/api/products", methods=["GET"])
def get_products():
    products = load_products()
    return jsonify(products), 200


# GET product by ID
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


# POST - Add a new product
@app.route("/api/products", methods=["POST"])
def add_product():

    # Check whether request contains JSON
    if not request.is_json:
        return jsonify({
            "status": "error",
            "errors": {
                "body": "Request body must be JSON."
            }
        }), 415

    data = request.get_json(silent=True)

    errors = validate_product(data)

    if errors:
        return jsonify({
            "status": "error",
            "errors": errors
        }), 400

    products = load_products()

    # Generate a new product ID
    new_id = max(
        [product["id"] for product in products],
        default=0
    ) + 1

    new_product = {
        "id": new_id,
        "name": data["name"].strip(),
        "price": data["price"],
        "in_stock": data["in_stock"],
        "tags": data["tags"]
    }

    products.append(new_product)
    save_products(products)

    return jsonify(new_product), 201


# PUT - Update an existing product
@app.route("/api/products/<int:product_id>", methods=["PUT"])
def update_product(product_id):

    # Check whether request contains JSON
    if not request.is_json:
        return jsonify({
            "status": "error",
            "errors": {
                "body": "Request body must be JSON."
            }
        }), 415

    data = request.get_json(silent=True)

    errors = validate_product(data)

    if errors:
        return jsonify({
            "status": "error",
            "errors": errors
        }), 400

    products = load_products()

    for product in products:
        if product["id"] == product_id:

            product["name"] = data["name"].strip()
            product["price"] = data["price"]
            product["in_stock"] = data["in_stock"]
            product["tags"] = data["tags"]

            save_products(products)

            return jsonify(product), 200

    return jsonify({
        "error": "Product not found",
        "product_id": product_id
    }), 404


# POST - Classify a product description using the trained AI model
@app.route("/api/classify", methods=["POST"])
def classify_product():
    # Check whether request contains JSON
    if not request.is_json:
        return jsonify({
            "status": "error",
            "errors": {
                "description": "Request body must be JSON."
            }
        }), 415

    data = request.get_json(silent=True)

    # Validate that the JSON body is an object
    if not isinstance(data, dict):
        return jsonify({
            "status": "error",
            "errors": {
                "description": "Request body must be a JSON object."
            }
        }), 400

    # Validate the description field
    if "description" not in data:
        return jsonify({
            "status": "error",
            "errors": {
                "description": "Description is required."
            }
        }), 400

    description = data["description"]

    if not isinstance(description, str):
        return jsonify({
            "status": "error",
            "errors": {
                "description": "Description must be a string."
            }
        }), 400

    cleaned_description = description.strip()

    if len(cleaned_description) < 10:
        return jsonify({
            "status": "error",
            "errors": {
                "description": "Description must be at least 10 characters long."
            }
        }), 400

    # Make sure the model is available
    if category_model is None:
        return jsonify({
            "status": "error",
            "errors": {
                "model": "Category model is not available. Run the training notebook first."
            }
        }), 500

    # Predict the category and confidence
    predicted_category = category_model.predict([cleaned_description])[0]
    probabilities = category_model.predict_proba([cleaned_description])[0]
    classes = list(category_model.classes_)
    confidence = float(probabilities[classes.index(predicted_category)])

    return jsonify({
        "category": predicted_category,
        "confidence": round(confidence, 2)
    }), 200


if __name__ == "__main__":
    app.run(debug=True)

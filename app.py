
from flask import Flask, jsonify, request
import json
import os
import logging
import joblib
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# JSON file location
DATA_FILE = "products.json"

# Load the trained category model once when the app starts
MODEL_FILE = "category_model.joblib"
category_model = None

if os.path.exists(MODEL_FILE):
    try:
        category_model = joblib.load(MODEL_FILE)
    except Exception:
        logger.exception("Failed to load category model at startup.")
        category_model = None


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

    # Validate description (optional field used for AI classification/similarity)
    description = data.get("description")
    if description is not None and not isinstance(description, str):
        errors["description"] = "Description must be a string."
    elif isinstance(description, str) and len(description.strip()) < 10:
        errors["description"] = "Description must be at least 10 characters long."

    # Validate category (optional; if omitted, AI may predict it)
    category = data.get("category")
    if category is not None and not isinstance(category, str):
        errors["category"] = "Category must be a string."
    elif isinstance(category, str) and not category.strip():
        errors["category"] = "Category must not be empty."

    return errors


def get_product_description(product):
    description = product.get("description")
    if isinstance(description, str):
        return description.strip()
    return ""


def predict_category(description):
    if category_model is None:
        raise RuntimeError("Category model is not available.")

    cleaned_description = description.strip()
    if len(cleaned_description) < 10:
        raise ValueError("Description must be at least 10 characters long for AI classification.")

    predicted_category = category_model.predict([cleaned_description])[0]
    probabilities = category_model.predict_proba([cleaned_description])[0]
    classes = list(category_model.classes_)
    confidence = float(probabilities[classes.index(predicted_category)])
    return predicted_category, round(confidence, 2)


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

    # Preserve optional description when provided
    if isinstance(data.get("description"), str):
        new_product["description"] = data["description"].strip()

    # Category handling: user-supplied category takes precedence over AI
    if isinstance(data.get("category"), str) and data.get("category").strip():
        new_product["category"] = data["category"].strip()
        new_product["category_source"] = "user"
    else:
        description = new_product.get("description", "")
        try:
            predicted_category, confidence = predict_category(description)
        except ValueError as e:
            return jsonify({
                "status": "error",
                "errors": {
                    "description": str(e)
                }
            }), 400
        except Exception:
            logger.exception("Model prediction failed during product creation.")
            return jsonify({
                "status": "error",
                "message": "Category prediction failed. Please provide a category or try again later."
            }), 500

        new_product["category"] = predicted_category
        new_product["category_source"] = "ai"
        new_product["category_confidence"] = confidence
        new_product["needs_review"] = confidence < 0.60

    products.append(new_product)
    save_products(products)

    response = dict(new_product)
    if response.get("category_source") == "ai" and response.get("needs_review") is True:
        response["message"] = "AI predicted category has low confidence. Please confirm the predicted category."

    return jsonify(response), 201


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

            # Preserve/update optional fields without breaking existing records
            if isinstance(data.get("description"), str):
                product["description"] = data["description"].strip()
            if isinstance(data.get("category"), str) and data.get("category").strip():
                product["category"] = data["category"].strip()
                product["category_source"] = "user"
                product.pop("category_confidence", None)
                product.pop("needs_review", None)

            save_products(products)

            return jsonify(product), 200

    return jsonify({
        "error": "Product not found",
        "product_id": product_id
    }), 404


# GET - Return the three most similar products by description
@app.route("/api/products/<int:product_id>/similar", methods=["GET"])
def get_similar_products(product_id):
    products = load_products()

    selected_product = None
    for product in products:
        if product["id"] == product_id:
            selected_product = product
            break

    if selected_product is None:
        return jsonify({
            "status": "error",
            "message": "Product not found.",
            "product_id": product_id
        }), 404

    selected_description = get_product_description(selected_product)
    candidates = []
    candidate_descriptions = []

    for product in products:
        if product["id"] == product_id:
            continue
        description = get_product_description(product)
        if not description:
            continue
        candidates.append(product)
        candidate_descriptions.append(description)

    if not selected_description or not candidates:
        return jsonify({
            "product_id": product_id,
            "similar_products": []
        }), 200

    try:
        from sklearn.feature_extraction.text import TfidfVectorizer

        vectorizer = TfidfVectorizer()
        tfidf_matrix = vectorizer.fit_transform([selected_description] + candidate_descriptions)
        similarity_scores = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()
    except Exception:
        logger.exception("Failed to compute similar products.")
        return jsonify({
            "status": "error",
            "message": "Could not compute similar products at this time."
        }), 500

    ranked = []
    for index, score in enumerate(similarity_scores):
        product = candidates[index]
        ranked.append({
            "id": product["id"],
            "name": product.get("name"),
            "description": product.get("description", ""),
            "category": product.get("category"),
            "similarity_score": round(float(score), 4)
        })

    ranked.sort(key=lambda item: item["similarity_score"], reverse=True)
    top_similar = [item for item in ranked if item["similarity_score"] > 0][:3]

    return jsonify({
        "product_id": product_id,
        "similar_products": top_similar
    }), 200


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
            "message": "Category model is not available. Please try again later."
        }), 500

    try:
        predicted_category, confidence = predict_category(cleaned_description)
    except ValueError as e:
        return jsonify({
            "status": "error",
            "errors": {
                "description": str(e)
            }
        }), 400
    except Exception:
        logger.exception("Model prediction failed during classification.")
        return jsonify({
            "status": "error",
            "message": "Category prediction failed. Please try again later."
        }), 500

    return jsonify({
        "category": predicted_category,
        "confidence": confidence
    }), 200


if __name__ == "__main__":
    app.run(debug=True)

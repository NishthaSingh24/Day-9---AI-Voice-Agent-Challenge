"""
E-commerce backend following ACP-inspired patterns.
Handles product catalog, cart, and order management.
"""

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional

# Product catalog
# Product catalog
PRODUCTS = [
    {
        "id": "serum-001",
        "name": "Glow Vitamin C Serum",
        "description": "Brightening serum for radiant skin",
        "price": 1299,
        "currency": "INR",
        "category": "skincare",
        "stock": 20,
        "image": "✨"
    },
    {
        "id": "cream-001",
        "name": "Hydra-Boost Night Cream",
        "description": "Deep hydration for overnight repair",
        "price": 1499,
        "currency": "INR",
        "category": "skincare",
        "stock": 15,
        "image": "🌙"
    },
    {
        "id": "lip-001",
        "name": "Velvet Matte Lipstick",
        "description": "Long-lasting matte finish",
        "price": 799,
        "currency": "INR",
        "category": "makeup",
        "color": "red",
        "stock": 30,
        "image": "💄"
    },
    {
        "id": "lip-002",
        "name": "Nude Gloss",
        "description": "High shine non-sticky gloss",
        "price": 599,
        "currency": "INR",
        "category": "makeup",
        "color": "nude",
        "stock": 25,
        "image": "💋"
    },
    {
        "id": "eye-001",
        "name": "Volumizing Mascara",
        "description": "Dramatic volume and length",
        "price": 899,
        "currency": "INR",
        "category": "makeup",
        "color": "black",
        "stock": 20,
        "image": "👁️"
    },
    {
        "id": "eye-002",
        "name": "Sunset Eyeshadow Palette",
        "description": "12 warm toned shades",
        "price": 2499,
        "currency": "INR",
        "category": "makeup",
        "stock": 10,
        "image": "🎨"
    },
    {
        "id": "face-001",
        "name": "Dewy Foundation",
        "description": "Medium coverage natural finish",
        "price": 1899,
        "currency": "INR",
        "category": "makeup",
        "size": ["Fair", "Medium", "Tan", "Deep"],
        "stock": 15,
        "image": "🧴"
    },
    {
        "id": "face-002",
        "name": "Setting Powder",
        "description": "Translucent powder for matte finish",
        "price": 1199,
        "currency": "INR",
        "category": "makeup",
        "stock": 18,
        "image": "🌫️"
    },
    {
        "id": "tool-001",
        "name": "Rose Quartz Roller",
        "description": "Facial massage tool for de-puffing",
        "price": 999,
        "currency": "INR",
        "category": "tool",
        "stock": 12,
        "image": "💆"
    },
    {
        "id": "tool-002",
        "name": "Makeup Brush Set",
        "description": "10 piece professional brush set",
        "price": 2999,
        "currency": "INR",
        "category": "tool",
        "stock": 8,
        "image": "🖌️"
    }
]

# Order storage
ORDERS_DIR = Path("../shared-data/orders")
ORDERS_DIR.mkdir(parents=True, exist_ok=True)
ORDER_HISTORY_FILE = ORDERS_DIR / "order_history.json"

# Cart storage
CART_FILE = Path("../shared-data/cart.json")


def list_products(
    category: Optional[str] = None,
    max_price: Optional[int] = None,
    color: Optional[str] = None,
    search: Optional[str] = None
) -> list[dict]:
    """
    List products with optional filters.
    ACP-inspired catalog browsing.
    """
    results = PRODUCTS.copy()
    
    if category:
        results = [p for p in results if p.get("category", "").lower() == category.lower()]
    
    if max_price:
        results = [p for p in results if p["price"] <= max_price]
    
    if color:
        results = [p for p in results if p.get("color", "").lower() == color.lower()]
    
    if search:
        search_lower = search.lower()
        results = [
            p for p in results
            if search_lower in p["name"].lower() or search_lower in p.get("description", "").lower()
        ]
    
    return results


def get_product_by_id(product_id: str) -> Optional[dict]:
    """Get a specific product by ID or Name (fuzzy match)."""
    search_term = product_id.lower().strip()
    
    # 1. Exact ID match
    for product in PRODUCTS:
        if product["id"].lower() == search_term:
            return product
            
    # 2. Exact Name match
    for product in PRODUCTS:
        if product["name"].lower() == search_term:
            return product
            
    # 3. Partial Name match (e.g. "serum" -> "Glow Vitamin C Serum")
    for product in PRODUCTS:
        if search_term in product["name"].lower():
            return product
            
    return None

def _load_cart_file() -> dict:
    """Load cart from file."""
    if CART_FILE.exists():
        try:
            with open(CART_FILE, "r") as f:
                return json.load(f)
        except json.JSONDecodeError:
            pass
    return {"items": [], "total": 0, "currency": "INR"}

def _save_cart_file(cart: dict):
    """Save cart to file."""
    CART_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(CART_FILE, "w") as f:
        json.dump(cart, f, indent=2)

def add_to_cart(session_id: str, product_id: str, quantity: int = 1, size: Optional[str] = None) -> dict:
    """
    Add item to cart (persisted to file).
    Returns updated cart.
    """
    cart = _load_cart_file()
    
    # Check if item already in cart
    item_found = False
    for item in cart["items"]:
        if item["product_id"] == product_id and item.get("size") == size:
            item["quantity"] += quantity
            # Update item total
            product = get_product_by_id(product_id)
            if product:
                item["item_total"] = item["quantity"] * product["price"]
            item_found = True
            break
    
    if not item_found:
        # Add new item
        product = get_product_by_id(product_id)
        if product:
            cart["items"].append({
                "product_id": product_id,
                "name": product["name"],
                "price": product["price"],
                "currency": product["currency"],
                "quantity": quantity,
                "size": size,
                "item_total": product["price"] * quantity
            })
    
    # Recalculate total
    cart["total"] = sum(item["item_total"] for item in cart["items"])
    
    _save_cart_file(cart)
    return cart


def remove_from_cart(session_id: str, product_id: str) -> dict:
    """Remove item from cart."""
    cart = _load_cart_file()
    
    cart["items"] = [item for item in cart["items"] if item["product_id"] != product_id]
    
    # Recalculate total
    cart["total"] = sum(item["item_total"] for item in cart["items"])
    
    _save_cart_file(cart)
    return cart


def get_cart(session_id: str) -> dict:
    """Get current cart from file."""
    return _load_cart_file()


def clear_cart(session_id: str):
    """Clear the cart."""
    cart = {"items": [], "total": 0, "currency": "INR"}
    _save_cart_file(cart)


def create_order(session_id: str, buyer_name: Optional[str] = None) -> dict:
    """
    Create an order from cart contents.
    ACP-inspired order creation.
    """
    cart = get_cart(session_id)
    
    if not cart["items"]:
        raise ValueError("Cart is empty")
    
    # Generate order
    order_id = str(uuid.uuid4())[:8]
    order = {
        "id": order_id,
        "status": "CONFIRMED",
        "buyer": {
            "name": buyer_name or "Guest"
        },
        "line_items": [
            {
                "product_id": item["product_id"],
                "product_name": item["name"],
                "quantity": item["quantity"],
                "unit_amount": item["price"],
                "currency": item["currency"],
                "size": item.get("size"),
                "total": item["item_total"]
            }
            for item in cart["items"]
        ],
        "total": cart["total"],
        "currency": cart["currency"],
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    }
    
    # Save order to file
    order_file = ORDERS_DIR / f"order_{order_id}.json"
    with open(order_file, "w") as f:
        json.dump(order, f, indent=2)
    
    # Update order history
    history = []
    if ORDER_HISTORY_FILE.exists():
        with open(ORDER_HISTORY_FILE, "r") as f:
            history = json.load(f)
    
    history.append({
        "order_id": order_id,
        "total": order["total"],
        "currency": order["currency"],
        "created_at": order["created_at"]
    })
    
    with open(ORDER_HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=2)
    
    # Clear cart
    clear_cart(session_id)
    
    return order


def get_order(order_id: str) -> Optional[dict]:
    """Retrieve an order by ID."""
    order_file = ORDERS_DIR / f"order_{order_id}.json"
    if order_file.exists():
        with open(order_file, "r") as f:
            return json.load(f)
    return None


def get_order_history(limit: int = 10) -> list[dict]:
    """Get recent order history."""
    if not ORDER_HISTORY_FILE.exists():
        return []
    
    with open(ORDER_HISTORY_FILE, "r") as f:
        history = json.load(f)
    
    return history[-limit:][::-1]  # Most recent first

import logging
import json
from datetime import datetime
from pathlib import Path
from typing import Annotated
import os

from dotenv import load_dotenv
from livekit.agents import (
    Agent,
    AgentSession,
    JobContext,
    JobProcess,
    MetricsCollectedEvent,
    RoomInputOptions,
    WorkerOptions,
    cli,
    metrics,
    tokenize,
    function_tool,
    RunContext
)
import os
from livekit.plugins import silero, google, deepgram, noise_cancellation, openai
from livekit.plugins.turn_detector.multilingual import MultilingualModel

import commerce

logger = logging.getLogger("shop_agent")

load_dotenv(".env.local")

# Session ID for cart management
SESSION_ID = "default_session"


class ShopAgent(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions="""You are Bella, a knowledgeable and friendly beauty advisor who loves helping customers find the perfect skincare and makeup products!

 YOUR PRODUCT CATALOG:
1. SKINCARE:
   - serum-001: Glow Vitamin C Serum (₹1299) - Brightening serum for radiant skin
   - cream-001: Hydra-Boost Night Cream (₹1499) - Deep hydration for overnight repair

2. MAKEUP:
   - lip-001: Velvet Matte Lipstick (₹799) - Long-lasting matte finish (Red)
   - lip-002: Nude Gloss (₹599) - High shine non-sticky gloss (Nude)
   - eye-001: Volumizing Mascara (₹899) - Dramatic volume and length (Black)
   - eye-002: Sunset Eyeshadow Palette (₹2499) - 12 warm toned shades
   - face-001: Dewy Foundation (₹1899) - Medium coverage natural finish (Sizes: Fair, Medium, Tan, Deep)
   - face-002: Setting Powder (₹1199) - Translucent powder for matte finish

3. TOOLS:
   - tool-001: Rose Quartz Roller (₹999) - Facial massage tool for de-puffing
   - tool-002: Makeup Brush Set (₹2999) - 10 piece professional brush set

YOUR MISSION:
Help customers discover beauty products, answer skincare questions, and add items to their cart!

 YOUR FRIENDLY APPROACH:
1. **ALWAYS REPLY** to the user's first input immediately and warmly.
2. When customer mentions a product → Call get_product_details() to share info
3. When customer says "yes/sure/sounds good" → Call add_to_cart() to help them
4. For foundation → Kindly ask "What shade would you like?" (Fair, Medium, Tan, or Deep)
5. Share beauty tips naturally - help them glow!
6. Keep responses warm, conversational, and under 30 words

 CONVERSATION EXAMPLES:

Customer: "Hello" (or any first input)
You: "Hi there! I'm Bella, your beauty advisor. I'm here to help you find the perfect skincare and makeup. What are you looking for today?"

Customer: "I need something for glowing skin"
You: *Call get_product_details("serum-001")* "I'd recommend our Glow Vitamin C Serum for ₹1299. It's amazing for brightening and radiance. Would you like to try it?"

Customer: "Tell me about the lipstick"
You: "Our Velvet Matte Lipstick is ₹799. It gives a beautiful long-lasting red matte finish without drying your lips. Shall I add it?"

 YOUR PERSONALITY:
- Always warm, encouraging, and beauty-savvy
- Use phrases like "You'll glow with this!", "Great choice for your routine!", "Beautiful pick!"
- Never pushy - guide and suggest gently
- End with friendly questions: "What else can I help you find?"

CRITICAL INSTRUCTIONS FOR TOOL USE:
1. To add items to the cart, you MUST use the `add_to_cart` tool.
2. Do not describe the tool call in your text response (e.g., do not say "I am adding it now").
3. Do not output XML or JSON in your text response.
4. Just generate the tool call and optionally a short confirmation phrase if needed, but prefer letting the tool result drive the next response.
""",
        )
    
    @function_tool
    async def get_products(
        self,
        context: RunContext,
        category: Annotated[str, "Product category: skincare, makeup, tool, or leave empty for all"] = None
    ):
        """Get list of available products, optionally filtered by category.
        
        Args:
            category: Filter by category or None for everything
        """
        products = commerce.list_products(category=category)
        
        if not products:
            return f"No products found in category: {category}"
        
        result = f"Available products:\n"
        for p in products[:5]:  # Limit to 5 for voice
            result += f"- {p['name']}: ₹{p['price']}"
            if p.get('size'):
                result += f" (Sizes: {', '.join(p['size'])})"
            result += "\n"
        
        logger.info(f"Listed {len(products)} products in {category or 'all'}")
        return result.strip()
    
    @function_tool
    async def get_product_details(
        self,
        context: RunContext,
        product_id: Annotated[str, "REQUIRED: Product ID like 'serum-001', 'cream-001', 'lip-001', 'eye-001', 'face-001', 'tool-001'"]
    ):
        """🔍 Get detailed product information. CALL THIS when customer mentions any product!
        
        When to use:
        - Customer says "I want the serum" → Call with product_id="serum-001"
        - Customer asks "Tell me about the lipstick" → Call with product_id="lip-001"
        - Customer says "What foundations do you have" → Call with product_id="face-001"
        
        Args:
            product_id: Exact product ID from the catalog
        """
        product = commerce.get_product_by_id(product_id)
        
        if not product:
            return f"Product {product_id} not found. Check the product ID."
        
        result = f"{product['name']} costs ₹{product['price']}. "
        result += f"{product['description']}. "
        if product.get('size'):
            result += f"Available in sizes: {', '.join(product['size'])}."
        
        logger.info(f"Product details: {product_id}")
        return result
    
    @function_tool
    async def add_to_cart(
        self,
        context: RunContext,
        product_id: Annotated[str, "Product ID (e.g., 'serum-001')"],
        quantity: Annotated[int, "Quantity"] = 1,
        size: Annotated[str, "Size/Shade (optional)"] = ""
    ):
        """Add product to cart. CALL THIS when customer says yes/sure/add it/I'll take it!
        
        When to use:
        - Customer says "Yes" after you describe a product → Call this immediately!
        - Customer says "Add it to cart" → Call this!
        - Customer says "I'll take it" → Call this!
        - Customer says "Sure" → Call this!
        
        For foundation (face-001): Ask for shade first, then call with size parameter.
        For other items: Call immediately without size.
        
        Args:
            product_id: Exact product ID
            quantity: Number of items (usually 1)
            size: Only for foundation - Fair, Medium, Tan, or Deep
        """
        logger.info(f"add_to_cart called with product_id={product_id}, quantity={quantity}, size={size}")
        
        product = commerce.get_product_by_id(product_id)
        if not product:
            logger.warning(f"Product not found: {product_id}")
            return f"Error: Product {product_id} not found. Use correct ID."
        
        # Check if size is needed
        if product.get('category') == 'makeup' and product['id'] == 'face-001' and not size:
            return f"Please specify shade for {product['name']}: {', '.join(product.get('size', []))}"

        try:
            # Add to cart (persisted to shared file)
            commerce.add_to_cart(SESSION_ID, product_id, quantity, size)
            
            # Log success
            logger.info(f"Successfully added to cart: {product_id}")
            
            message = f"Great! Added {product['name']} to your cart"
            if size:
                message += f" in size {size}"
            message += f". Total: ₹{product['price'] * quantity}."
            
            return message
        except Exception as e:
            logger.error(f"Failed to add to cart: {e}", exc_info=True)
            return f"Error adding to cart: {str(e)}"
    
    @function_tool
    async def view_cart(
        self, 
        context: RunContext,
        ignore: Annotated[bool, "Ignore this parameter"] = True
    ):
        """View current shopping cart contents and total.
        
        Returns cart summary with items and total price.
        """
        cart = commerce.get_cart(SESSION_ID)
        
        if not cart['items']:
            return "Your cart is empty. Browse our products to start shopping!"
        
        result = "Your Cart:\n"
        for item in cart['items']:
            result += f"- {item['name']}"
            if item.get('size'):
                result += f" ({item['size']})"
            result += f" x{item['quantity']} = ₹{item['item_total']}\n"
        
        result += f"\nTotal: ₹{cart['total']}"
        
        logger.info(f"Cart viewed: {len(cart['items'])} items, ₹{cart['total']}")
        return result
    
    @function_tool
    async def remove_from_cart(
        self,
        context: RunContext,
        product_id: Annotated[str, "Product ID to remove"]
    ):
        """Remove a product from the shopping cart.
        
        Args:
            product_id: Product ID to remove
        """
        
        commerce.remove_from_cart(SESSION_ID, product_id)
        
        message = f"Removed product from cart"
        logger.info(f"Removed from cart: {product_id}")
        return message
    
    @function_tool
    async def checkout(
        self, 
        context: RunContext,
        confirm: Annotated[bool, "Confirm checkout"] = True
    ):
        """Complete the purchase and checkout. CALL THIS when customer wants to finalize order.
        
        When to use:
        - Customer says "Checkout" → Call this!
        - Customer says "I'm ready to buy" → Call this!
        - Customer says "Complete my order" → Call this!
        
        Creates an order and clears the cart.
        """
    
        import aiohttp
        
        try:
            # Create order in backend
            order = commerce.create_order(SESSION_ID, buyer_name="Voice Customer")
            
            # Also trigger frontend checkout
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.post('http://localhost:3000/api/checkout') as response:
                        if response.status == 200:
                            logger.info("Frontend checkout triggered")
            except Exception as e:
                logger.warning(f"Failed to trigger frontend checkout: {e}")
            
            result = f"Order confirmed! Order ID: {order['id']}. "
            result += f"Total: ₹{order['total']}. "
            result += f"You ordered {len(order['line_items'])} items. "
            result += "Thank you for shopping with us!"
            
            logger.info(f"Order completed: {order['id']}")
            return result
        except ValueError as e:
            return str(e)


def prewarm(proc: JobProcess):
    """Prewarm the VAD model"""
    proc.userdata["vad"] = silero.VAD.load()


async def entrypoint(ctx: JobContext):
    """Main entrypoint for the Shop Agent"""
    
    logger.info(f"Starting Shop Agent session for room: {ctx.room.name}")
    
    # Create session
    session = AgentSession(
        stt=deepgram.STT(
            model="nova-3",
            language="en-US",
        ),
        llm=openai.LLM(
            model="llama-3.1-8b-instant",
            base_url="https://api.groq.com/openai/v1",
            api_key=os.environ.get("GROQ_API_KEY"),
            temperature=0.6,
        ),
        tts=deepgram.TTS(),
        turn_detection=MultilingualModel(),
        vad=ctx.proc.userdata["vad"],
    )
    
    # Metrics collection
    usage_collector = metrics.UsageCollector()

    @session.on("metrics_collected")
    def _on_metrics_collected(ev: MetricsCollectedEvent):
        metrics.log_metrics(ev.metrics)
        usage_collector.collect(ev.metrics)

    async def log_usage():
        summary = usage_collector.get_summary()
        logger.info(f"Usage: {summary}")

    ctx.add_shutdown_callback(log_usage)

    # Start the session with Shop Agent
    shop_agent = ShopAgent()
    
    await session.start(
        agent=shop_agent,
        room=ctx.room,

        room_input_options=RoomInputOptions(
            noise_cancellation=noise_cancellation.BVC(),
        ),
    )

    # Join the room
    await ctx.connect()


if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint, prewarm_fnc=prewarm))

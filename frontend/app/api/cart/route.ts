import { NextResponse } from 'next/server';
import { readFile, writeFile, mkdir } from 'fs/promises';
import { join } from 'path';
import { existsSync } from 'fs';

export const dynamic = 'force-dynamic';

// Cart file path
const CART_FILE = join(process.cwd(), '..', 'shared-data', 'cart.json');

// Load cart from file
async function loadCart() {
  try {
    if (existsSync(CART_FILE)) {
      const data = await readFile(CART_FILE, 'utf-8');
      return JSON.parse(data);
    }
  } catch (error) {
    console.error('Failed to load cart:', error);
  }
  return { items: [], total: 0, currency: 'INR' };
}

// Save cart to file
async function saveCart(cartData: any) {
  try {
    const dir = join(process.cwd(), '..', 'shared-data');
    if (!existsSync(dir)) {
      await mkdir(dir, { recursive: true });
    }
    await writeFile(CART_FILE, JSON.stringify(cartData, null, 2));
  } catch (error) {
    console.error('Failed to save cart:', error);
  }
}

// For backward compatibility
export const cart = { items: [], total: 0, currency: 'INR' };

export async function GET() {
  const cart = await loadCart();
  console.log('GET /api/cart - Current cart:', JSON.stringify(cart));
  return NextResponse.json(cart);
}

export async function POST(request: Request) {
  const body = await request.json();
  const { product_id, quantity = 1, size } = body;
  
  console.log('POST /api/cart - Adding:', { product_id, quantity, size });
  
  // Import products directly
  const PRODUCTS = [
    { id: "serum-001", name: "Glow Vitamin C Serum", price: 1299, currency: "INR" },
    { id: "cream-001", name: "Hydra-Boost Night Cream", price: 1499, currency: "INR" },
    { id: "lip-001", name: "Velvet Matte Lipstick", price: 799, currency: "INR" },
    { id: "lip-002", name: "Nude Gloss", price: 599, currency: "INR" },
    { id: "eye-001", name: "Volumizing Mascara", price: 899, currency: "INR" },
    { id: "eye-002", name: "Sunset Eyeshadow Palette", price: 2499, currency: "INR" },
    { id: "face-001", name: "Dewy Foundation", price: 1899, currency: "INR" },
    { id: "face-002", name: "Setting Powder", price: 1199, currency: "INR" },
    { id: "tool-001", name: "Rose Quartz Roller", price: 999, currency: "INR" },
    { id: "tool-002", name: "Makeup Brush Set", price: 2999, currency: "INR" }
  ];
  
  const product = PRODUCTS.find((p: any) => p.id === product_id);
  
  if (!product) {
    return NextResponse.json({ error: 'Product not found' }, { status: 404 });
  }
  
  // Load current cart
  const cart = await loadCart();
  
  // Check if item already in cart
  const existingItem = cart.items.find((item: any) => 
    item.product_id === product_id && item.size === size
  );
  
  if (existingItem) {
    existingItem.quantity += quantity;
    existingItem.item_total = existingItem.quantity * existingItem.price;
  } else {
    cart.items.push({
      product_id,
      name: product.name,
      price: product.price,
      currency: product.currency,
      quantity,
      size,
      item_total: product.price * quantity
    });
  }
  
  // Recalculate total
  cart.total = cart.items.reduce((sum: number, item: any) => sum + item.item_total, 0);
  
  // Save cart
  await saveCart(cart);
  
  console.log('POST /api/cart - Cart saved:', JSON.stringify(cart));
  
  return NextResponse.json(cart);
}

export async function DELETE() {
  // Clear cart
  const cart = { items: [], total: 0, currency: 'INR' };
  await saveCart(cart);
  return NextResponse.json(cart);
}

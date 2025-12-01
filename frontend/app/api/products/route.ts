import { NextResponse } from 'next/server';

// Mock products data (in production, this would come from backend)
const PRODUCTS = [
  {
    id: "serum-001",
    name: "Glow Vitamin C Serum",
    description: "Brightening serum for radiant skin",
    price: 1299,
    currency: "INR",
    category: "skincare",
    stock: 20,
    image: "✨"
  },
  {
    id: "cream-001",
    name: "Hydra-Boost Night Cream",
    description: "Deep hydration for overnight repair",
    price: 1499,
    currency: "INR",
    category: "skincare",
    stock: 15,
    image: "🌙"
  },
  {
    id: "lip-001",
    name: "Velvet Matte Lipstick",
    description: "Long-lasting matte finish (Red)",
    price: 799,
    currency: "INR",
    category: "makeup",
    stock: 25,
    image: "💄"
  },
  {
    id: "lip-002",
    name: "Nude Gloss",
    description: "High shine non-sticky gloss (Nude)",
    price: 599,
    currency: "INR",
    category: "makeup",
    stock: 30,
    image: "💋"
  },
  {
    id: "eye-001",
    name: "Volumizing Mascara",
    description: "Dramatic volume and length (Black)",
    price: 899,
    currency: "INR",
    category: "makeup",
    stock: 20,
    image: "👁️"
  },
  {
    id: "eye-002",
    name: "Sunset Eyeshadow Palette",
    description: "12 warm toned shades",
    price: 2499,
    currency: "INR",
    category: "makeup",
    stock: 10,
    image: "🎨"
  },
  {
    id: "face-001",
    name: "Dewy Foundation",
    description: "Medium coverage natural finish",
    price: 1899,
    currency: "INR",
    category: "makeup",
    size: ["Fair", "Medium", "Tan", "Deep"],
    stock: 15,
    image: "🧴"
  },
  {
    id: "face-002",
    name: "Setting Powder",
    description: "Translucent powder for matte finish",
    price: 1199,
    currency: "INR",
    category: "makeup",
    stock: 18,
    image: "✨"
  },
  {
    id: "tool-001",
    name: "Rose Quartz Roller",
    description: "Facial massage tool for de-puffing",
    price: 999,
    currency: "INR",
    category: "tool",
    stock: 12,
    image: "💆‍♀️"
  },
  {
    id: "tool-002",
    name: "Makeup Brush Set",
    description: "10 piece professional brush set",
    price: 2999,
    currency: "INR",
    category: "tool",
    stock: 8,
    image: "🖌️"
  }
];

export async function GET() {
  return NextResponse.json(PRODUCTS);
}

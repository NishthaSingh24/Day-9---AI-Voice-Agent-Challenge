'use client';

import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'motion/react';
import { ShoppingCart, Package, Plus, Check } from 'lucide-react';
import { cn } from '@/lib/utils';

interface Product {
  id: string;
  name: string;
  description: string;
  price: number;
  currency: string;
  category: string;
  color?: string;
  size?: string[];
  stock: number;
  image: string;
}

interface ProductCatalogProps {
  className?: string;
}

export function ProductCatalog({ className }: ProductCatalogProps) {
  const [products, setProducts] = useState<Product[]>([]);
  const [cart, setCart] = useState<any[]>([]);
  const [addedItems, setAddedItems] = useState<Set<string>>(new Set());

  useEffect(() => {
    // Load products from backend
    const loadProducts = async () => {
      try {
        const response = await fetch('/api/products');
        if (response.ok) {
          const data = await response.json();
          setProducts(data);
        }
      } catch (err) {
        console.error('Failed to load products:', err);
      }
    };
    loadProducts();
  }, []);

  const handleAddToCart = async (product: Product) => {
    try {
      const response = await fetch('/api/cart', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          product_id: product.id,
          quantity: 1,
        }),
      });

      if (response.ok) {
        const updatedCart = await response.json();
        setCart(updatedCart.items);
        
        // Show checkmark animation
        setAddedItems(prev => new Set(prev).add(product.id));
        setTimeout(() => {
          setAddedItems(prev => {
            const next = new Set(prev);
            next.delete(product.id);
            return next;
          });
        }, 2000);
      }
    } catch (error) {
      console.error('Failed to add to cart:', error);
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, x: -100 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ duration: 0.4 }}
      className={cn('bg-white/80 backdrop-blur-md border border-pink-200 rounded-lg shadow-xl overflow-hidden w-80', className)}
    >
      {/* Header */}
      <div className="relative bg-pink-50 border-b border-pink-100 px-4 py-3">
        <div className="flex items-center gap-2">
          <Package className="w-6 h-6 text-pink-500" />
          <div className="flex-1">
            <h3 className="font-bold text-base text-pink-600">BEAUTY CATALOG</h3>
            <p className="text-xs text-pink-400">{products.length} items available</p>
          </div>
          <div className="relative">
            <ShoppingCart className="w-5 h-5 text-pink-400" />
            {cart.length > 0 && (
              <span className="absolute -top-2 -right-2 bg-pink-500 text-white text-xs font-bold rounded-full w-5 h-5 flex items-center justify-center">
                {cart.length}
              </span>
            )}
          </div>
        </div>
      </div>

      {/* Product List */}
      <div className="p-4 space-y-3 max-h-[70vh] overflow-y-auto custom-scrollbar">
        <AnimatePresence>
          {products.map((product, index) => (
            <motion.div
              key={product.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.05 }}
              className="bg-white border border-pink-100 rounded-lg p-3 hover:border-pink-300 hover:shadow-md transition-all"
            >
              <div className="flex gap-3">
                {/* Product Image/Icon */}
                <div className="flex-shrink-0 w-12 h-12 bg-pink-50 rounded-full flex items-center justify-center text-2xl border border-pink-100">
                  {product.image}
                </div>

                {/* Product Info */}
                <div className="flex-1 min-w-0">
                  <h4 className="font-bold text-sm text-gray-800 truncate">{product.name}</h4>
                  <p className="text-xs text-gray-500 line-clamp-2 mb-1">{product.description}</p>
                  
                  <div className="flex items-center justify-between">
                    <span className="text-base font-bold text-pink-600">₹{product.price}</span>
                    <span className="text-xs text-gray-400">{product.stock} in stock</span>
                  </div>

                  {product.size && (
                    <div className="mt-1 flex gap-1">
                      {product.size.slice(0, 4).map(size => (
                        <span key={size} className="text-[10px] px-1.5 py-0.5 bg-pink-50 border border-pink-100 rounded text-pink-400">
                          {size}
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              </div>

              {/* Add to Cart Button */}
              <motion.button
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                onClick={() => handleAddToCart(product)}
                disabled={addedItems.has(product.id)}
                className={cn(
                  'w-full mt-3 py-2 rounded-full font-bold text-xs uppercase tracking-wider transition-all',
                  addedItems.has(product.id)
                    ? 'bg-green-100 border border-green-200 text-green-600'
                    : 'bg-pink-500 text-white hover:bg-pink-600 shadow-sm hover:shadow-pink-200'
                )}
              >
                {addedItems.has(product.id) ? (
                  <span className="flex items-center justify-center gap-2">
                    <Check className="w-4 h-4" />
                    ADDED
                  </span>
                ) : (
                  <span className="flex items-center justify-center gap-2">
                    <Plus className="w-4 h-4" />
                    ADD TO CART
                  </span>
                )}
              </motion.button>
            </motion.div>
          ))}
        </AnimatePresence>

        {products.length === 0 && (
          <div className="text-center py-8 text-gray-500">
            <Package className="w-12 h-12 mx-auto mb-2 opacity-50" />
            <p className="text-sm">Loading products...</p>
          </div>
        )}
      </div>
    </motion.div>
  );
}

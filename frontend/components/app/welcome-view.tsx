import { Button } from '@/components/livekit/button';
import { useState, useEffect } from 'react';
import { motion } from 'motion/react';
import { ShoppingCart, Mic } from 'lucide-react';

interface WelcomeViewProps {
  startButtonText: string;
  onStartCall: () => void;
}

export const WelcomeView = ({
  startButtonText,
  onStartCall,
  ref,
}: React.ComponentProps<'div'> & WelcomeViewProps) => {
  const [particles, setParticles] = useState<Array<{x: number, y: number, targetX: number, targetY: number, duration: number}>>([]);
  
  useEffect(() => {
    // Generate particles only on client side
    const newParticles = [...Array(50)].map(() => ({
      x: Math.random() * window.innerWidth,
      y: Math.random() * window.innerHeight,
      targetX: Math.random() * window.innerWidth,
      targetY: Math.random() * window.innerHeight,
      duration: 20 + Math.random() * 40,
    }));
    setParticles(newParticles);
  }, []);

  return (

    <div ref={ref} className="relative h-full w-full overflow-hidden bg-pink-50">
      {/* Soft Pink Gradient Background */}
      <div className="absolute inset-0 bg-[radial-gradient(circle_at_50%_50%,rgba(255,255,255,0.8),rgba(255,230,240,0.5))]" />
      
      {/* Soft Glow Orbs */}
      <div className="absolute inset-0 overflow-hidden">
        <motion.div
          className="absolute top-20 left-20 w-96 h-96 bg-pink-200 rounded-full filter blur-[100px] opacity-40"
          animate={{
            scale: [1, 1.2, 1],
            opacity: [0.4, 0.6, 0.4],
          }}
          transition={{
            duration: 8,
            repeat: Infinity,
            ease: 'easeInOut',
          }}
        />
        <motion.div
          className="absolute bottom-20 right-20 w-96 h-96 bg-purple-200 rounded-full filter blur-[100px] opacity-40"
          animate={{
            scale: [1, 1.3, 1],
            opacity: [0.4, 0.6, 0.4],
          }}
          transition={{
            duration: 10,
            repeat: Infinity,
            ease: 'easeInOut',
          }}
        />
      </div>

      {/* Floating Particles */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        {particles.map((particle, i) => (
          <motion.div
            key={i}
            className="absolute w-1 h-1 bg-white rounded-full"
            style={{
              boxShadow: '0 0 4px rgba(255, 192, 203, 0.8)',
            }}
            initial={{
              x: particle.x,
              y: particle.y,
            }}
            animate={{
              y: [null, particle.targetY],
              x: [null, particle.targetX],
              opacity: [0, 0.8, 0],
            }}
            transition={{
              duration: particle.duration,
              repeat: Infinity,
              ease: 'linear',
            }}
          />
        ))}
      </div>

      <section className="relative flex flex-col items-center justify-center text-center px-4 h-full">
        {/* Glassmorphism Card */}
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, ease: 'easeOut' }}
          className="bg-white/60 backdrop-blur-xl border border-white/50 rounded-3xl shadow-2xl max-w-2xl w-full p-12"
        >
          {/* Icon */}
          <motion.div
            initial={{ scale: 0, rotate: -180 }}
            animate={{ scale: 1, rotate: 0 }}
            transition={{ duration: 0.6, delay: 0.2, type: "spring", bounce: 0.4 }}
            className="mb-8 inline-block"
          >
            <div className="relative">
              <div className="absolute inset-0 bg-pink-200 blur-xl rounded-full" />
              <div className="relative bg-white p-6 rounded-full shadow-lg border-2 border-pink-100">
                <ShoppingCart className="w-16 h-16 text-pink-500" strokeWidth={2} />
              </div>
            </div>
          </motion.div>

          {/* Title */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3, duration: 0.5 }}
          >
            <h1 className="text-5xl md:text-6xl font-black mb-4 text-gray-800 tracking-tight">
              BEAUTY STORE
            </h1>
            <p className="text-xl text-pink-500 font-bold mb-2 tracking-wide">
              VOICE-POWERED SHOPPING
            </p>
            <p className="text-gray-500 max-w-md mx-auto text-base leading-relaxed">
              Shop with your voice! Browse skincare & makeup, add to cart, and checkout - all hands-free
            </p>
          </motion.div>

          {/* Button */}
          <motion.div
            initial={{ opacity: 0, scale: 0.8 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ delay: 0.5, duration: 0.4 }}
            className="mt-10"
          >
            <Button 
              variant="primary" 
              size="lg" 
              onClick={onStartCall} 
              className="bg-pink-500 hover:bg-pink-600 text-white rounded-full w-64 h-14 text-lg font-bold shadow-lg hover:shadow-pink-200 transition-all duration-300 hover:scale-105"
            >
              <Mic className="w-5 h-5 mr-2" />
              {startButtonText}
            </Button>
          </motion.div>

          {/* Feature Tags */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.7, duration: 0.5 }}
            className="mt-10 flex flex-wrap gap-3 justify-center"
          >
            {[
              { icon: '🛍️', text: 'BROWSE' },
              { icon: '🛒', text: 'ADD TO CART' },
              { icon: '💳', text: 'CHECKOUT' },
              { icon: '📦', text: 'TRACK ORDERS' }
            ].map((item, i) => (
              <motion.span
                key={item.text}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                whileHover={{ scale: 1.05, y: -2 }}
                transition={{ delay: 0.8 + i * 0.1 }}
                className="bg-white/80 border border-pink-100 text-gray-600 px-4 py-2 rounded-full text-xs font-bold tracking-wider shadow-sm"
              >
                <span className="mr-1.5">{item.icon}</span>
                {item.text}
              </motion.span>
            ))}
          </motion.div>
        </motion.div>

        {/* Footer */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 1, duration: 0.5 }}
          className="mt-8"
        >
          <p className="text-gray-400 text-sm">
            Need help getting set up? Check out the{' '}
            <a
              target="_blank"
              rel="noopener noreferrer"
              href="https://docs.livekit.io/agents/start/voice-ai/"
              className="text-pink-500 underline hover:text-pink-600 transition-colors"
            >
              Voice AI quickstart
            </a>
          </p>
        </motion.div>
      </section>
    </div>
  );
};

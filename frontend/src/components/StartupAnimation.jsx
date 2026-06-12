import { AnimatePresence, motion } from 'framer-motion';
import { useEffect, useState } from 'react';
import { bootSteps } from '../animations/boot.js';

export default function StartupAnimation({ onComplete }) {
  const [step, setStep] = useState(0);

  useEffect(() => {
    const id = setInterval(() => {
      setStep(current => {
        if (current >= bootSteps.length - 1) {
          clearInterval(id);
          setTimeout(onComplete, 650);
          return current;
        }
        return current + 1;
      });
    }, 650);
    return () => clearInterval(id);
  }, [onComplete]);

  return (
    <AnimatePresence>
      <motion.div className="fixed inset-0 z-50 flex items-center justify-center bg-void hud-grid" exit={{ opacity: 0 }} transition={{ duration: 0.8 }}>
        <div className="absolute inset-0 scanline" />
        <div className="text-center">
          <motion.div
            className="mx-auto mb-8 h-44 w-44 rounded-full border border-cyanCore/50 shadow-neon"
            animate={{ rotate: 360, scale: [1, 1.08, 1] }}
            transition={{ rotate: { duration: 3, repeat: Infinity, ease: 'linear' }, scale: { duration: 1.4, repeat: Infinity } }}
          />
          <p className="font-display text-3xl font-semibold uppercase tracking-[0.4em] text-cyanCore">JARVIS</p>
          <p className="mt-4 text-sm uppercase tracking-[0.32em] text-white/60">{bootSteps[step]}</p>
        </div>
      </motion.div>
    </AnimatePresence>
  );
}

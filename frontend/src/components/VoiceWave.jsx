import { motion } from 'framer-motion';

export default function VoiceWave({ active }) {
  return (
    <div className="flex h-16 items-center justify-center gap-1.5">
      {Array.from({ length: 34 }).map((_, i) => (
        <motion.span
          key={i}
          className="w-1 rounded-full bg-cyanCore shadow-neon"
          animate={{ height: active ? [8, 18 + ((i * 7) % 34), 10] : [8, 12, 8], opacity: active ? [0.45, 1, 0.5] : 0.35 }}
          transition={{ duration: 0.7 + (i % 5) * 0.08, repeat: Infinity, ease: 'easeInOut' }}
        />
      ))}
    </div>
  );
}

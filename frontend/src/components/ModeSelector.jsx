import { AnimatePresence, motion } from 'framer-motion';
import { X } from 'lucide-react';

export default function ModeSelector({ open, onClose, modes = [], activeMode, onSelect }) {
  return (
    <AnimatePresence>
      {open && (
        <motion.div
          className="absolute right-6 top-20 z-50 w-full max-w-md p-2"
          initial={{ opacity: 0, y: -6 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -6 }}
        >
          <motion.div
            className="overflow-hidden rounded-[1rem] border border-cyanCore/20 bg-black/90 shadow-neon"
            initial={{ opacity: 0, y: 8, scale: 0.98 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 8, scale: 0.98 }}
            transition={{ type: 'spring', stiffness: 260, damping: 24 }}
          >
            <div className="flex items-center justify-between border-b border-cyanCore/10 px-6 py-5">
              <div>
                <p className="text-xs uppercase tracking-[0.3em] text-cyan-400">Mode Selector</p>
                <h2 className="mt-2 text-2xl font-semibold text-white">Choose your JARVIS personality</h2>
              </div>
              <button
                onClick={onClose}
                className="rounded-full border border-white/10 bg-white/5 px-3 py-2 text-white/80 transition hover:bg-white/10"
                aria-label="Close mode selector"
              >
                <X size={18} />
              </button>
            </div>

            <div className="grid gap-4 p-6 lg:grid-cols-2">
              {modes.map((mode) => {
                const isActive = activeMode?.key === mode.key;
                return (
                  <button
                    key={mode.key}
                    onClick={() => onSelect(mode.key)}
                    className={`group flex flex-col items-start gap-4 rounded-3xl border p-5 text-left transition hover:-translate-y-1 hover:border-cyan-400/40 hover:bg-white/5 ${
                      isActive ? 'border-cyan-400/70 bg-cyan-400/10 shadow-[0_0_0_1px_rgba(53,216,255,0.2)]' : 'border-cyanCore/10 bg-white/5'
                    }`}
                  >
                    <div className="flex items-center gap-3">
                      <span className="text-3xl" style={{ color: mode.color }}>
                        {mode.icon}
                      </span>
                      <div>
                        <p className="text-lg font-semibold text-white">{mode.label}</p>
                        <p className="text-xs uppercase tracking-[0.28em] text-white/50">{isActive ? 'Active mode' : 'Tap to switch'}</p>
                      </div>
                    </div>
                    <p className="text-sm leading-6 text-white/70">{mode.description}</p>
                  </button>
                );
              })}
            </div>

            <div className="flex flex-wrap items-center justify-between gap-3 border-t border-cyanCore/10 px-6 py-4 text-white/70">
              <p className="text-sm">One-click switching keeps the experience instant and transparent.</p>
              <button
                onClick={onClose}
                className="rounded-full border border-cyanCore/20 bg-cyanCore/10 px-4 py-2 text-sm font-semibold uppercase tracking-[0.2em] text-cyan-200 transition hover:bg-cyanCore/15"
              >
                Close panel
              </button>
            </div>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}

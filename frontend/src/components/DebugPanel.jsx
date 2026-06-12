import { useState } from 'react';

export default function DebugPanel({ wakeActive, clapActive, micActive, lastEvent }) {
  const [open, setOpen] = useState(false);
  const [sensitivity, setSensitivity] = useState('medium');
  const [saving, setSaving] = useState(false);

  const updateSensitivity = async (level) => {
    setSaving(true);
    try {
      const res = await fetch('/api/voice/sensitivity', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ sensitivity: level })
      });
      if (res.ok) {
        setSensitivity(level);
      }
    } catch (e) {
      console.error('Sensitivity update failed', e);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="absolute left-6 top-6 z-40">
      <button onClick={() => setOpen((s) => !s)} className="rounded-full bg-white/5 px-3 py-2 text-xs">
        {open ? 'Hide Debug' : 'Show Debug'}
      </button>
      {open && (
        <div className="mt-2 w-80 rounded-2xl border border-white/10 bg-black/80 p-3 text-sm">
          <p className="text-xs text-white/50">Developer Panel</p>
          <div className="mt-2 space-y-2">
            <div className="flex items-center justify-between">
              <span>Wake Word</span>
              <span className={`ml-2 rounded-full px-2 text-xs ${wakeActive ? 'bg-emerald-500 text-black' : 'bg-red-500 text-white'}`}>{wakeActive ? 'Running' : 'Offline'}</span>
            </div>
            <div className="flex items-center justify-between">
              <span>Clap Detector</span>
              <span className={`ml-2 rounded-full px-2 text-xs ${clapActive ? 'bg-emerald-500 text-black' : 'bg-red-500 text-white'}`}>{clapActive ? 'Running' : 'Offline'}</span>
            </div>
            <div className="flex items-center justify-between">
              <span>Microphone</span>
              <span className={`ml-2 rounded-full px-2 text-xs ${micActive ? 'bg-emerald-500 text-black' : 'bg-red-500 text-white'}`}>{micActive ? 'Connected' : 'Not Found'}</span>
            </div>
            <div className="pt-2 border-t border-white/5">
              <p className="text-xs text-white/50">Sensitivity</p>
              <div className="mt-2 flex flex-wrap gap-2">
                {['low', 'medium', 'high'].map((level) => (
                  <button
                    key={level}
                    onClick={() => updateSensitivity(level)}
                    disabled={saving}
                    className={`rounded-full px-3 py-1 text-xs uppercase ${sensitivity === level ? 'bg-cyan-400 text-black' : 'bg-white/5 text-white hover:bg-white/10'}`}>
                    {level}
                  </button>
                ))}
              </div>
            </div>
            <div className="pt-2 border-t border-white/5">
              <p className="text-xs text-white/50">Last Event</p>
              <pre className="whitespace-pre-wrap text-xs mt-1">{lastEvent ? JSON.stringify(lastEvent, null, 2) : '—'}</pre>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

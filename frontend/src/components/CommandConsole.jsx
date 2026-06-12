import { Send, Terminal } from 'lucide-react';
import { useState } from 'react';

export default function CommandConsole({ transcript, response, logs, onSubmit }) {
  const [value, setValue] = useState('');

  const submit = event => {
    event.preventDefault();
    if (!value.trim()) return;
    onSubmit(value.trim());
    setValue('');
  };

  return (
    <section className="border border-cyanCore/20 bg-black/35 backdrop-blur-xl">
      <div className="grid h-40 grid-cols-[1fr_1fr_1.2fr] gap-4 p-4">
        <div className="overflow-hidden">
          <p className="mb-2 text-xs uppercase tracking-[0.24em] text-cyanCore">User Speech</p>
          <p className="text-sm text-white/75">{transcript || 'Awaiting wake word: Jarvis'}</p>
        </div>
        <div className="overflow-hidden">
          <p className="mb-2 text-xs uppercase tracking-[0.24em] text-cyanCore">AI Response</p>
          <p className="text-sm text-white/75">{response || 'Systems online.'}</p>
        </div>
        <div className="overflow-hidden">
          <p className="mb-2 flex items-center gap-2 text-xs uppercase tracking-[0.24em] text-cyanCore"><Terminal size={14} /> Command History</p>
          <div className="no-scrollbar h-20 overflow-y-auto text-xs text-white/60">
            {logs.map((log, index) => <p key={`${log}-${index}`}>{log}</p>)}
          </div>
        </div>
      </div>
      <form onSubmit={submit} className="flex border-t border-cyanCore/10">
        <input
          value={value}
          onChange={event => setValue(event.target.value)}
          placeholder="Try: Switch to teacher mode, or ask what modes are available"
          className="flex-1 bg-transparent px-4 py-3 text-sm text-white outline-none placeholder:text-white/35"
        />
        <button className="flex w-14 items-center justify-center border-l border-cyanCore/10 text-cyanCore hover:bg-cyanCore/10" aria-label="Send command">
          <Send size={18} />
        </button>
      </form>
    </section>
  );
}

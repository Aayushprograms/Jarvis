import GlassCard from './GlassCard.jsx';

function Meter({ label, value }) {
  const normalized = Math.round(value ?? 0);
  return (
    <div className="space-y-2">
      <div className="flex justify-between text-xs uppercase text-white/60">
        <span>{label}</span>
        <span>{normalized}%</span>
      </div>
      <div className="h-2 overflow-hidden bg-white/8">
        <div className="h-full bg-cyanCore shadow-neon" style={{ width: `${normalized}%` }} />
      </div>
    </div>
  );
}

export default function SystemStats({ stats }) {
  const speed = stats.network ? `${(stats.network.download_bps / 1024).toFixed(1)} KB/s` : 'scanning';
  return (
    <GlassCard title="System" accent="Live">
      <div className="space-y-5">
        <Meter label="CPU" value={stats.cpu} />
        <Meter label="RAM" value={stats.ram} />
        <Meter label="Disk" value={stats.disk} />
        <Meter label="Battery" value={stats.battery ?? 100} />
        <div className="border-t border-cyanCore/10 pt-4">
          <div className="flex justify-between text-sm">
            <span className="text-white/60">Internet</span>
            <span className="text-cyanCore">{speed}</span>
          </div>
        </div>
        <div>
          <p className="mb-2 text-xs uppercase tracking-[0.24em] text-white/40">Running Apps</p>
          <div className="grid grid-cols-2 gap-2 text-xs text-white/70">
            {(stats.processes || []).slice(0, 8).map(process => (
              <span key={`${process.pid}-${process.name}`} className="truncate border border-cyanCore/10 px-2 py-1">
                {process.name}
              </span>
            ))}
          </div>
        </div>
      </div>
    </GlassCard>
  );
}

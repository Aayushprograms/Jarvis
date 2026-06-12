import GlassCard from './GlassCard.jsx';

const headlines = [
  'Neural interface standby',
  'Automation permissions nominal',
  'Browser control module ready',
  'Voice synthesis calibrated'
];

export default function NewsPanel() {
  return (
    <GlassCard title="Intel Feed">
      <div className="space-y-3">
        {headlines.map(item => (
          <div key={item} className="border-l-2 border-cyanCore/70 bg-white/[0.03] px-3 py-2 text-sm text-white/75">
            {item}
          </div>
        ))}
      </div>
    </GlassCard>
  );
}

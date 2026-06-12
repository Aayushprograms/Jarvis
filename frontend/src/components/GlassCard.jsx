export default function GlassCard({ title, accent, children, className = '' }) {
  return (
    <section className={`border border-cyanCore/20 bg-glass backdrop-blur-xl shadow-panel ${className}`}>
      {(title || accent) && (
        <header className="flex items-center justify-between border-b border-cyanCore/10 px-4 py-3">
          <h2 className="font-display text-sm font-semibold uppercase tracking-[0.28em] text-cyanCore">{title}</h2>
          {accent && <span className="text-xs font-semibold uppercase text-white/60">{accent}</span>}
        </header>
      )}
      <div className="p-4">{children}</div>
    </section>
  );
}

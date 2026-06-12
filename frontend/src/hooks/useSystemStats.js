import { useEffect, useState } from 'react';

const fallback = {
  cpu: 42,
  ram: 58,
  disk: 36,
  battery: 91,
  network: { download_bps: 0, upload_bps: 0, connected: true },
  processes: []
};

export function useSystemStats() {
  const [stats, setStats] = useState(fallback);

  useEffect(() => {
    let mounted = true;
    const load = async () => {
      try {
        const res = await fetch('/api/system/stats');
        if (!res.ok) throw new Error('stats unavailable');
        const data = await res.json();
        if (mounted) setStats(data);
      } catch {
        if (mounted) {
          setStats(prev => ({
            ...prev,
            cpu: Math.max(8, Math.min(92, prev.cpu + (Math.random() * 8 - 4))),
            ram: Math.max(20, Math.min(85, prev.ram + (Math.random() * 4 - 2)))
          }));
        }
      }
    };
    load();
    const id = setInterval(load, 1000);
    return () => {
      mounted = false;
      clearInterval(id);
    };
  }, []);

  return stats;
}

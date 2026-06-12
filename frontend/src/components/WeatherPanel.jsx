import { useEffect, useState } from 'react';
import GlassCard from './GlassCard.jsx';

export default function WeatherPanel() {
  const [weather, setWeather] = useState({ city: 'Scanning', condition: 'Atmospherics pending' });

  useEffect(() => {

  navigator.geolocation.getCurrentPosition(

    async (position) => {

      const lat = position.coords.latitude;
      const lon = position.coords.longitude;

      try {

        const res = await fetch(`/api/weather?lat=${lat}&lon=${lon}`);

        if (!res.ok) throw new Error(`weather unavailable: ${res.status}`);

        const data = await res.json();

        console.log('WEATHER:', data);

        setWeather(data);

      } catch (err) {

        console.error(err);

        setWeather({
          city: 'Offline',
          condition: 'Weather unavailable'
        });

      }

    },

    () => {

      fetch('/api/weather')
        .then(res => res.json())
        .then(setWeather)
        .catch(() => setWeather({
          city: 'Location denied',
          condition: 'Enable location access'
        }));

    }

  );

}, []);
  return (
    <GlassCard title="Weather">
      <div className="flex items-end justify-between">
        <div>
          <p className="font-display text-4xl font-semibold text-white">{weather.temperature ?? '--'}°</p>
          <p className="text-sm text-cyanCore">{weather.city}</p>
        </div>
        <div className="text-right text-sm text-white/65">
          <p>{weather.condition}</p>
          <p>Humidity {weather.humidity ?? '--'}%</p>
          <p>Wind {weather.wind ?? '--'} m/s</p>
        </div>
      </div>
    </GlassCard>
  );
}

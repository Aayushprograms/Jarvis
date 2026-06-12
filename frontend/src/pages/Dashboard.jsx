import { AnimatePresence, motion } from 'framer-motion';
import { Bot, CircleDot, Mic, Wifi, Menu } from 'lucide-react';
import { useCallback, useEffect, useRef, useState } from 'react';

import AIOrb from '../components/AIOrb.jsx';
import DebugPanel from '../components/DebugPanel.jsx';
import CommandConsole from '../components/CommandConsole.jsx';
import ModeSelector from '../components/ModeSelector.jsx';
import NewsPanel from '../components/NewsPanel.jsx';
import StartupAnimation from '../components/StartupAnimation.jsx';
import SystemStats from '../components/SystemStats.jsx';
import VoiceWave from '../components/VoiceWave.jsx';
import WeatherPanel from '../components/WeatherPanel.jsx';
import GlassCard from '../components/GlassCard.jsx';

import { useClock } from '../hooks/useClock.js';
import { useSystemStats } from '../hooks/useSystemStats.js';
import { useVoiceInput } from '../hooks/useVoiceInput.js';

export default function Dashboard() {
  const [booting, setBooting] = useState(true);
  const [transcript, setTranscript] = useState('');
  const [response, setResponse] = useState('');
  const [logs, setLogs] = useState([
    '[core] Interface loaded',
    '[voice] Wake word: Jarvis'
  ]);
  const [thinking, setThinking] = useState(false);
  const [activeMode, setActiveMode] = useState(null);
  const [availableModes, setAvailableModes] = useState([]);
  const [helpData, setHelpData] = useState(null);
  const [modePanelOpen, setModePanelOpen] = useState(false);
  const [showWelcome, setShowWelcome] = useState(false);
  const [modeLoadError, setModeLoadError] = useState('');
  const [toast, setToast] = useState({ message: '', type: 'info', active: false });
  const [wakeActive, setWakeActive] = useState(false);
  const [clapActive, setClapActive] = useState(false);
  const [micActive, setMicActive] = useState(false);
  const [lastEvent, setLastEvent] = useState(null);

  const isProcessingRef = useRef(false);
  const restartTimeoutRef = useRef(null);
  const toastTimeoutRef = useRef(null);

  const clock = useClock();
  const stats = useSystemStats();



  const loadModeState = async () => {
    try {
      const [currentRes, availableRes, helpRes] = await Promise.all([
        fetch('/api/mode/current'),
        fetch('/api/mode/available'),
        fetch('/api/help/modes')
      ]);

      if (!currentRes.ok || !availableRes.ok || !helpRes.ok) {
        throw new Error('Mode API error');
      }

      const [currentJson, availableJson, helpJson] = await Promise.all([
        currentRes.json(),
        availableRes.json(),
        helpRes.json()
      ]);

      setActiveMode(currentJson);
      setAvailableModes(availableJson);
      setHelpData(helpJson);

      const onboarded = window.localStorage.getItem('jarvis_mode_onboarded');
      setShowWelcome(helpJson.first_time && !onboarded);
    } catch (error) {
      console.error('Mode load failed', error);
      setModeLoadError('Unable to load JARVIS mode details.');
    }
  };

  const showToast = (message, type = 'info') => {
    setToast({ message, type, active: true });
    if (toastTimeoutRef.current) {
      clearTimeout(toastTimeoutRef.current);
    }
    toastTimeoutRef.current = setTimeout(() => {
      setToast((prev) => ({ ...prev, active: false }));
    }, 3200);
  };

  const handleModeSelect = async (modeKey) => {
    if (!modeKey) return;

    setThinking(true);
    setResponse('Engaging new mode...');

    try {
      const res = await fetch('/api/mode/select', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ mode: modeKey })
      });

      if (!res.ok) {
        throw new Error(`Mode selection failed: ${res.status}`);
      }

      const data = await res.json();
      setActiveMode(data);
      setModePanelOpen(false);
      setLogs((prev) => [`[mode] Switched to ${data.label}`, ...prev].slice(0, 18));
      setResponse(`Mode changed to ${data.label}.`);
      speak(`Mode changed to ${data.label}.`);
    } catch (error) {
      console.error('Mode switch error', error);
      setResponse('Unable to switch modes.');
      setLogs((prev) => [`[error] Mode switch failed`, ...prev].slice(0, 18));
    } finally {
      setThinking(false);
    }
  };

  const handleVoiceCommand = async (text) => {
    if (!text?.trim()) return false;

    try {
      const res = await fetch('/api/voice/command', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text })
      });

      if (!res.ok) {
        return false;
      }

      const data = await res.json();

      if (data.intent === 'mode_switch' && data.mode) {
        setActiveMode(data.mode);
        setResponse(data.message);
        setLogs((prev) => [`[voice] ${text}`, `[mode] ${data.message}`, ...prev].slice(0, 18));
        showToast(data.message, 'success');
        speak(data.message);
        return true;
      }

      if (data.intent === 'app_launch') {
        setResponse(data.message);
        setLogs((prev) => [`[voice] ${text}`, `[app] ${data.message}`, ...prev].slice(0, 18));
        if (data.success) {
          showToast(data.message, 'success');
          speak(data.message);
        } else {
          showToast(data.message, 'error');
          speak(data.message);
        }
        return true;
      }

      if (data.intent === 'website_launch') {
        setResponse(data.message);
        setLogs((prev) => [`[voice] ${text}`, `[website] ${data.message}`, ...prev].slice(0, 18));
        if (data.success) {
          showToast(data.message, 'success');
          speak(data.message);
        } else {
          showToast(data.message, 'error');
          speak(data.message);
        }
        return true;
      }

      if (data.intent === 'help' && data.modes) {
        const helpString = data.modes
          .map((mode) => `${mode.icon} ${mode.label}: ${mode.description}`)
          .join('\n');

        setResponse(`Available modes:\n${helpString}`);
        setLogs((prev) => [`[voice] ${text}`, `[help] Listed available modes`, ...prev].slice(0, 18));
        showToast('Modes list displayed.', 'info');
        speak('I listed the available modes.');
        return true;
      }
    } catch (error) {
      console.error('Voice command check failed', error);
    }

    return false;
  };

  // -------------------------
  // 🔊 SPEAK ENGINE
  // -------------------------
  const speak = (text, callback) => {
    if (!text) return;

    window.speechSynthesis.cancel();

    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 1.15;
    utterance.pitch = 1;
    utterance.volume = 1;

    utterance.onend = () => {
      isProcessingRef.current = false;

      restartTimeoutRef.current = setTimeout(() => {
        start();
      }, 300);

      if (callback) callback();
    };

    window.speechSynthesis.speak(utterance);
  };

  // -------------------------
  // 🎤 VOICE INPUT
  // -------------------------
  const startRef = useRef(null);

  const { listening, start, stop } = useVoiceInput((text) => {
    if (isProcessingRef.current) return;

    setTranscript(text);

    setLogs((prev) =>
      [`[voice] ${text}`, ...prev].slice(0, 18)
    );

    submit(text);
  });

  useEffect(() => {
    startRef.current = start;
  }, [start]);

  // -------------------------
  // 🚀 MAIN ENGINE
  // -------------------------
  const submit = useCallback(async (message) => {
    console.log("SUBMIT:", message);

    if (!message?.trim()) return;

    isProcessingRef.current = true;
    stop();

    setThinking(true);
    setResponse("Thinking...");

    try {
      const voiceHandled = await handleVoiceCommand(message);
      if (voiceHandled) {
        setThinking(false);
        return;
      }

      const cleaned = message
        .toLowerCase()
        .replace("jarvis", "")
        .replace("what is", "")
        .trim();

      const normalized = cleaned
        .replace(/\bx\b/g, "*")
        .replace(/times/g, "*")
        .replace(/plus/g, "+")
        .replace(/minus/g, "-")
        .replace(/divided by/g, "/");

      // -------------------------
      // 🧠 FAST MATH MODE
      // -------------------------
      if (/^[0-9+\-*/().\s]+$/.test(normalized)) {
        const result = Function(`"use strict"; return (${normalized})`)();
        const reply = `The answer is ${result}`;

        setResponse(reply);

        setLogs((prev) =>
          [`[jarvis] ${reply}`, ...prev].slice(0, 18)
        );

        setThinking(false);
        speak(reply);
        return;
      }

      // -------------------------
      // 🤖 CHAT MODE
      // -------------------------
      const res = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message })
      });

      if (!res.ok) {
        throw new Error(`Chat request failed: ${res.status}`);
      }

      const data = await res.json();

      const aiReply =
        data.reply ||
        data.response ||
        data.message ||
        "No response.";

      setResponse(aiReply);

      setLogs((prev) =>
        [`[jarvis] ${aiReply}`, ...prev].slice(0, 18)
      );

      setThinking(false);
      speak(aiReply);

    } catch (err) {
      const msg = "Core connection failed.";

      setResponse(msg);

      setLogs((prev) =>
        [`[error] ${msg}`, ...prev].slice(0, 18)
      );

      setThinking(false);
      speak(msg);
    }
  }, [stop]);

  // -------------------------
  // 🎤 MIC TOGGLE HANDLER
  // -------------------------
  const handleMic = () => {
    if (listening) {
      stop();
    } else {
      start();
    }
  };

  // Activation sound (short beep) using WebAudio
  const playActivationSound = () => {
    try {
      const ctx = new (window.AudioContext || window.webkitAudioContext)();
      const o = ctx.createOscillator();
      const g = ctx.createGain();
      o.type = 'sine';
      o.frequency.value = 880;
      g.gain.value = 0.001;
      o.connect(g);
      g.connect(ctx.destination);
      o.start();
      g.gain.exponentialRampToValueAtTime(0.5, ctx.currentTime + 0.02);
      g.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.18);
      setTimeout(() => { try { o.stop(); ctx.close(); } catch (e) {} }, 220);
    } catch (e) {
      // ignore audio failures
    }
  };

  // -------------------------
  // POLL VOICE STATUS AND REACT TO ACTIVATIONS
  // -------------------------
  useEffect(() => {
    const loadModeStateWithLogs = async () => {
      console.log('Mode fetch started');
      await loadModeState();
      console.log('Mode fetch completed');
    };

    loadModeStateWithLogs();

    let last = null;
    const poll = async () => {
      console.log('Voice status fetch started');
      try {
        const res = await fetch('/api/voice/status');
        console.log('Voice status fetch completed', res.status);
        if (!res.ok) return;
        const s = await res.json();
        setWakeActive(!!s.wakeword_running);
        setClapActive(!!s.clap_running);
        setMicActive(!!s.microphone_active);
        if (s.last_event && JSON.stringify(s.last_event) !== JSON.stringify(last)) {
          last = s.last_event;
          setLastEvent(s.last_event);
          const label = s.last_event.label || s.last_event.source || 'activation';
          const source = s.last_event.source || 'activation';
          showToast(`${source.toUpperCase()} detected: ${label}`, 'info');
          try { playActivationSound(); } catch (e) {}
          try { startRef.current?.(); } catch (e) {}
        }
      } catch (e) {
        console.error('Voice status fetch failed', e);
      }
    };

    poll();
    const iv = setInterval(poll, 5000);
    return () => clearInterval(iv);
  }, []);

  // -------------------------
  // UI
  // -------------------------
  return (
    <main className="relative h-screen overflow-hidden bg-black text-white hud-grid">

      <AnimatePresence>
        {booting && (
          <StartupAnimation onComplete={() => setBooting(false)} />
        )}
      </AnimatePresence>

      <div className="pointer-events-none absolute inset-0 scanline opacity-50" />

      <div className="relative z-10 flex h-full flex-col p-5">

        {/* HEADER */}
        <header className="mb-5 flex flex-wrap items-start justify-between gap-4 rounded-[2rem] border border-cyan-400/20 bg-black/40 px-4 py-4 backdrop-blur-xl shadow-neon">

          <div className="flex items-center gap-4">
            <Bot className="text-cyan-400" />
            <div>
              <p className="font-display text-lg font-semibold uppercase tracking-[0.3em] text-cyan-400">
                JARVIS
              </p>
              <p className="text-xs text-white/45">
                Neural Voice Core
              </p>
            </div>
          </div>

          <div className="flex items-center gap-4 rounded-3xl border border-white/10 bg-white/5 px-4 py-2 text-sm text-white/80 shadow-[inset_0_0_0_1px_rgba(53,216,255,0.08)]">
            <span className="text-2xl" style={{ color: activeMode?.color || '#35d8ff' }}>
              {activeMode?.icon || '💡'}
            </span>
            <div>
              <p className="font-semibold text-white">
                {activeMode?.label || 'Mode loading...'}
              </p>
              <p className="text-xs text-white/50">Current active mode</p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-3 text-sm text-white/70">
            <button
              onClick={() => setModePanelOpen(true)}
              className="flex items-center gap-2 rounded-full border border-cyanCore/20 bg-cyanCore/10 px-4 py-2 text-cyan-100 transition hover:bg-cyanCore/15"
            >
              <Menu size={16} />
              Mode Selector
            </button>

            <button
              onClick={handleMic}
              className={`flex items-center gap-2 rounded-full border border-white/10 px-4 py-2 transition ${
                listening ? 'border-cyan-400/70 text-cyan-400' : 'text-white/60 hover:border-white/20'
              }`}
            >
              <Mic className={listening ? 'text-cyan-400' : ''} />
              {listening ? 'Listening' : 'Mic'}
            </button>

            <div className="flex items-center gap-4">
              <div className="flex items-center gap-2">
                <span className={`h-3 w-3 rounded-full ${wakeActive ? 'bg-emerald-400' : 'bg-red-500'}`} />
                <span className="text-xs">Wake Word Active</span>
              </div>
              <div className="flex items-center gap-2">
                <span className={`h-3 w-3 rounded-full ${clapActive ? 'bg-emerald-400' : 'bg-red-500'}`} />
                <span className="text-xs">Clap Detection Active</span>
              </div>
              <div className="flex items-center gap-2">
                <span className={`h-3 w-3 rounded-full ${micActive ? 'bg-emerald-400' : 'bg-red-500'}`} />
                <span className="text-xs">Microphone Connected</span>
              </div>
            </div>

            <span className="flex items-center gap-2">
              <CircleDot className={listening ? 'text-cyan-400' : 'text-white/35'} />
              {listening ? 'Listening' : 'Standby'}
            </span>

            <span>
              <Wifi className="text-cyan-400 inline" /> Secure
            </span>

            {wakeActive && clapActive && micActive ? (
              <span className="rounded-full bg-emerald-500/10 px-3 py-1 text-xs text-emerald-300">SYSTEM READY</span>
            ) : null}
            <span>{clock.toLocaleTimeString()}</span>
          </div>
        </header>

        <DebugPanel wakeActive={wakeActive} clapActive={clapActive} micActive={micActive} lastEvent={lastEvent} />

        {/* GRID */}
        <div className="grid min-h-0 flex-1 grid-cols-[300px_1fr_320px] gap-5">

          <aside className="space-y-5 mt-2">
            {showWelcome && helpData && (
              <GlassCard title="Welcome to JARVIS Modes" accent="Beginner friendly">
                <p className="text-sm text-white/75">Choose a voice personality, switch instantly, and keep the interface glowing with your preferred style.</p>
                <div className="mt-4 space-y-3">
                  {helpData.modes.slice(0, 3).map((mode) => (
                    <div key={mode.key} className="rounded-3xl border border-cyan-400/10 bg-white/5 p-4">
                      <p className="flex items-center gap-2 text-sm font-semibold text-white">
                        <span style={{ color: mode.color }}>{mode.icon}</span>
                        {mode.label}
                      </p>
                      <p className="mt-1 text-xs leading-5 text-white/65">{mode.description}</p>
                    </div>
                  ))}
                </div>
                <div className="mt-4 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                  <p className="text-xs uppercase tracking-[0.24em] text-cyan-400">Try: "Switch to teacher mode" or "What modes are available?"</p>
                  <button
                    onClick={() => {
                      setShowWelcome(false);
                      window.localStorage.setItem('jarvis_mode_onboarded', 'true');
                    }}
                    className="rounded-full border border-cyanCore/20 bg-cyanCore/10 px-4 py-2 text-sm font-semibold uppercase tracking-[0.2em] text-cyan-100 transition hover:bg-cyanCore/15"
                  >
                    Got it
                  </button>
                </div>
              </GlassCard>
            )}

            <SystemStats stats={stats} />

            <GlassCard title="Automation">
              {['Open Chrome', 'Search Google', 'Screenshot', 'Volume'].map(i => (
                <p key={i} className="border border-cyan-400/10 px-3 py-2">{i}</p>
              ))}
            </GlassCard>
          </aside>

          <section className="flex flex-col items-center justify-center">
            <AIOrb active={listening || thinking} speaking={thinking} />
            <VoiceWave active={listening || thinking} />

            <motion.p
              className="mt-3 text-cyan-400 uppercase tracking-[0.3em]"
              animate={{ opacity: thinking ? [0.4, 1, 0.4] : 0.8 }}
            >
              {thinking ? "Processing" : listening ? "Listening" : "Say Jarvis"}
            </motion.p>
          </section>

          <aside className="space-y-5">
            <WeatherPanel />

            <GlassCard title="Date">
              <p className="text-xl">{clock.toDateString()}</p>
            </GlassCard>

            <NewsPanel />
          </aside>

        </div>

        {/* CONSOLE */}
        <div className="mt-5">
          <CommandConsole
            transcript={transcript}
            response={response}
            logs={logs}
            onSubmit={submit}
          />
        </div>

        <ModeSelector
          open={modePanelOpen}
          onClose={() => setModePanelOpen(false)}
          modes={availableModes}
          activeMode={activeMode}
          onSelect={handleModeSelect}
        />

        <div className={`pointer-events-none fixed bottom-6 right-6 z-50 w-full max-w-xs transition-opacity duration-300 ${toast.active ? 'opacity-100' : 'opacity-0'}`}>
          <div className={`rounded-3xl border border-cyanCore/20 bg-black/90 p-4 shadow-neon ${toast.type === 'error' ? 'ring-2 ring-red-500/40' : toast.type === 'success' ? 'ring-2 ring-emerald-400/30' : 'ring-2 ring-cyan-400/20'}`}>
            <p className="text-sm uppercase tracking-[0.24em] text-white/50">System</p>
            <p className="mt-2 text-sm text-white">{toast.message}</p>
          </div>
        </div>
      </div>
    </main>
  );
}

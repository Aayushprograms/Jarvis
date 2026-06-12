import { useRef, useState } from 'react';

export function useVoiceInput(onResult) {
  const [listening, setListening] = useState(false);
  const recognitionRef = useRef(null);
  const lastTextRef = useRef("");

  const start = () => {
    const SpeechRecognition =
      window.SpeechRecognition || window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
      alert('Speech Recognition is not supported in this browser.');
      return;
    }

    const recognition = new SpeechRecognition();

    // ✅ FIXED SETTINGS (IMPORTANT)
    recognition.lang = 'en-US';
    recognition.continuous = true;     // 🔥 KEEP ALWAYS LISTENING
    recognition.interimResults = false;

    recognition.onstart = () => {
      setListening(true);
      console.log("🎤 Listening started");
    };

    recognition.onresult = (event) => {
      const text =
        event.results[event.results.length - 1][0].transcript.trim();

      console.log('User said:', text);

      // 🚫 avoid duplicate triggers
      if (!text || text === lastTextRef.current) return;

      lastTextRef.current = text;

      // send to dashboard
      onResult?.(text);
    };

    recognition.onerror = (event) => {
      console.error('Speech error:', event.error);
    };

    recognition.onend = () => {
      console.log("🎤 Recognition ended");

      setListening(false);

      // 🔥 AUTO RESTART (Jarvis always-on mode)
      setTimeout(() => {
        try {
          recognition.start();
        } catch (e) {
          console.warn("Restart blocked:", e.message);
        }
      }, 300);
    };

    recognition.start();
    recognitionRef.current = recognition;
  };

  const stop = () => {
    try {
      recognitionRef.current?.stop();
    } catch (e) {
      console.warn("Stop error:", e.message);
    }

    setListening(false);
    console.log("🎤 Manually stopped");
  };

  return {
    listening,
    start,
    stop,
  };
}
import { useCallback, useEffect, useRef, useState } from 'react';

export function useVoiceInput(onResult) {
  const [listening, setListening] = useState(false);

  const recognitionRef = useRef(null);
  const onResultRef = useRef(onResult);

  useEffect(() => {
    onResultRef.current = onResult;
  }, [onResult]);

  const start = useCallback(() => {
    if (listening) return;

    const SpeechRecognition =
      window.SpeechRecognition ||
      window.webkitSpeechRecognition;

    console.log('SpeechRecognition:', SpeechRecognition);

    if (!SpeechRecognition) {
      alert('Speech Recognition is not supported in this browser.');
      return;
    }

    const recognition = new SpeechRecognition();

    recognition.lang = 'en-US';
    recognition.continuous = false;
    recognition.interimResults = true;

    recognition.onstart = () => {
      console.log('🎤 Listening started');
      setListening(true);
    };

    recognition.onresult = (event) => {
      let finalText = '';

      for (let i = event.resultIndex; i < event.results.length; i++) {
        if (event.results[i].isFinal) {
          finalText += event.results[i][0].transcript;
        }
      }

      finalText = finalText.trim();
      if (!finalText) return;

      console.log('VOICE DETECTED:', finalText);

      if (onResultRef.current) {
        onResultRef.current(finalText);
      }
    };

    recognition.onerror = (event) => {
      console.error('Speech recognition error:', event.error);
      setListening(false);
    };

    recognition.onend = () => {
      console.log('🎤 Listening stopped');
      setListening(false);

      setTimeout(() => {
        if (recognitionRef.current) {
          start();
        }
      }, 500);
    };

    recognition.start();
    recognitionRef.current = recognition;
  }, [listening]);

  const stop = useCallback(() => {
    if (recognitionRef.current) {
      recognitionRef.current.onend = null;
      recognitionRef.current.stop();
      recognitionRef.current = null;
    }

    setListening(false);
  }, []);

  return {
    listening,
    start,
    stop,
  };
}

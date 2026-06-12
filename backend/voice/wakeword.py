import os
import threading
import time
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

# Configuration
WAKE_WORDS = ["jarvis", "hey jarvis", "okay jarvis"]
COOLDOWN_SECONDS = 2.0
LISTEN_INTERVAL = 0.2  # seconds between audio reads to keep CPU low

# Implementation notes:
# - Preferably use Porcupine (pvporcupine) for production. This module
#   attempts to use Porcupine if available. If not present, a lightweight
#   fallback uses a very small-period speech check via the system microphone
#   and tries to match wake words using a local offline keyword check.
# - Imports for heavy audio libs are deferred to runtime to avoid import errors.

class WakeWordListener:
    def __init__(self, callback=None, sensitivity='medium'):
        self.callback = callback
        self.sensitivity = sensitivity
        self._running = False
        self._thread = None
        self._last_activation = 0
        self._use_porcupine = False
        self._porcupine = None

        try:
            import pvporcupine
            self._porcupine_module = pvporcupine
            self._porcupine_access_key = os.getenv('PORCUPINE_ACCESS_KEY') or os.getenv('PV_PORCUPINE_ACCESS_KEY')
            if self._porcupine_access_key:
                self._use_porcupine = True
                logger.info('Porcupine available for wake word detection.')
            else:
                self._use_porcupine = False
                logger.warning('Porcupine imported but no access key provided. Falling back to speech-based wakeword detection.')
        except Exception:
            self._use_porcupine = False
            logger.info('Porcupine not available - using fallback wake word detector.')

    def _porcupine_loop(self):
        try:
            import pyaudio
            if self._porcupine_access_key:
                porcupine = self._porcupine_module.create(
                    access_key=self._porcupine_access_key,
                    keywords=["jarvis"],
                    sensitivities=[0.5]
                )
            else:
                raise RuntimeError('Porcupine access key is required for wake word detection')
            pa = pyaudio.PyAudio()
            # Log microphone info if available
            try:
                info = pa.get_default_input_device_info()
                mic_name = info.get('name') if isinstance(info, dict) else str(info)
                logger.info('Microphone Initialized: %s', mic_name)
                print('Microphone Initialized')
            except Exception:
                logger.exception('Unable to query default input device via pyaudio')
            audio_stream = pa.open(
                rate=porcupine.sample_rate,
                channels=1,
                format=pyaudio.paInt16,
                input=True,
                frames_per_buffer=porcupine.frame_length)

            logger.info('Porcupine wake loop started')
            try:
                while self._running:
                    pcm = audio_stream.read(porcupine.frame_length, exception_on_overflow=False)
                    import struct
                    pcm_unpacked = struct.unpack_from("h" * porcupine.frame_length, pcm)
                    keyword_index = porcupine.process(pcm_unpacked)
                    if keyword_index >= 0:
                        print('WAKE WORD DETECTED')
                        self._on_wake_detected(source='porcupine', label='jarvis', confidence=0.95)
            finally:
                try:
                    audio_stream.stop_stream()
                    audio_stream.close()
                except Exception:
                    pass
                try:
                    pa.terminate()
                except Exception:
                    pass
                try:
                    porcupine.delete()
                except Exception:
                    pass
        except ModuleNotFoundError as e:
            logger.warning('Porcupine runtime requirement missing (%s); falling back to speech-based detector.', e)
            # fall back to the lighter fallback implementation
            self._use_porcupine = False
            self._fallback_loop()
        except Exception:
            logger.exception('Error in porcupine loop; falling back to speech-based detector')
            self._use_porcupine = False
            try:
                self._fallback_loop()
            except Exception:
                logger.exception('Fallback wake loop also failed')

    def _fallback_loop(self):
        # Lightweight fallback: periodically check short audio snippets for keyword using speech_recognition
        try:
            import speech_recognition as sr
        except Exception:
            logger.warning('speech_recognition not available; fallback wakeword disabled.')
            self._running = False
            return

        r = sr.Recognizer()
        mic = None
        try:
            mic = sr.Microphone()
        except Exception:
            logger.warning('No microphone found for fallback wakeword.')
            print('Microphone not found for wakeword fallback')
            self._running = False
            return

        logger.info('Fallback wake loop started')
        print('Microphone Connected')
        with mic as source:
            r.adjust_for_ambient_noise(source, duration=1)
            while self._running:
                try:
                    audio = r.listen(source, timeout=LISTEN_INTERVAL, phrase_time_limit=2)
                    text = r.recognize_sphinx(audio).lower() if hasattr(r, 'recognize_sphinx') else r.recognize_google(audio).lower()
                    for phrase in WAKE_WORDS:
                        if phrase in text:
                            print('WAKE WORD DETECTED')
                            self._on_wake_detected(source='fallback', label=phrase, confidence=0.7)
                            break
                except sr.WaitTimeoutError:
                    continue
                except Exception:
                    # ignore noisy failures
                    continue
            self._running = False

    def _on_wake_detected(self, source: str, label: str, confidence: float):
        now = time.time()
        if now - self._last_activation < COOLDOWN_SECONDS:
            logger.debug('Wake detected but in cooldown; ignoring')
            return
        self._last_activation = now
        logger.info('[WAKE WORD] Detected: %s | Source: %s | Confidence: %.2f', label, source, confidence)
        if self.callback:
            try:
                self.callback(source=source, label=label, confidence=confidence, timestamp=datetime.utcnow().isoformat())
            except Exception:
                logger.exception('Wake callback error')

    def start_wake_listener(self):
        if self._running:
            return
        self._running = True
        if self._use_porcupine:
            self._thread = threading.Thread(target=self._porcupine_loop, name='wake-porcupine', daemon=True)
        else:
            self._thread = threading.Thread(target=self._fallback_loop, name='wake-fallback', daemon=True)
        self._thread.start()
        logger.info('WakeWordListener started')
        print('Wake Word Engine Started')
        print('Listening For Wake Word')

    def stop_wake_listener(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=1)
        logger.info('WakeWordListener stopped')


# Module-level instance (used by API/voice controller)
listener = WakeWordListener()


def start_wake_listener(callback=None, sensitivity='medium'):
    global listener
    if callback:
        listener.callback = callback
    listener.sensitivity = sensitivity
    listener.start_wake_listener()


def stop_wake_listener():
    global listener
    listener.stop_wake_listener()

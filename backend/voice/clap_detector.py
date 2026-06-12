import threading
import time
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

# Config
COOLDOWN_SECONDS = 2.0
SAMPLE_RATE = 16000
CHUNK_DURATION = 0.1  # seconds
CHUNK_SIZE = int(SAMPLE_RATE * CHUNK_DURATION)

# Sensitivity presets (RMS threshold)
SENSITIVITY_PRESETS = {
    'low': 0.2,
    'medium': 0.12,
    'high': 0.07
}

class ClapDetector:
    def __init__(self, callback=None, sensitivity='medium', double_clap=False):
        self.callback = callback
        self.sensitivity = sensitivity
        self.double_clap = double_clap
        self._running = False
        self._thread = None
        self._last_activation = 0

    def _rms(self, data):
        import numpy as np
        if not isinstance(data, np.ndarray):
            data = np.frombuffer(data, dtype='int16')
        return (np.sqrt((data.astype('float32')**2).mean()) / 32768.0)

    def _sd_loop(self):
        try:
            import sounddevice as sd
            import numpy as np
        except Exception:
            logger.warning('sounddevice or numpy not available; clap detection disabled')
            self._running = False
            return
        # Query default input device and log
        try:
            default_dev = sd.default.device
            try:
                dev_info = sd.query_devices(default_dev[0] if isinstance(default_dev, (list, tuple)) else default_dev)
            except Exception:
                dev_info = sd.query_devices(kind='input')
            mic_name = dev_info.get('name') if isinstance(dev_info, dict) else str(dev_info)
            logger.info('Microphone Initialized: %s', mic_name)
            print('Microphone Initialized')
        except Exception:
            logger.exception('Unable to query sounddevice input device')

        timeout = 0.01
        stream = sd.InputStream(samplerate=SAMPLE_RATE, channels=1, blocksize=CHUNK_SIZE)
        try:
            stream.start()
        except Exception:
            logger.warning('Unable to start audio input for clap detection')
            self._running = False
            return

        logger.info('ClapDetector started')
        print('Clap Detector Started')
        print('Listening For Clap Detection')
        buffer_times = []
        while self._running:
            try:
                data, _ = stream.read(CHUNK_SIZE)
                rms = self._rms(data)
                threshold = SENSITIVITY_PRESETS.get(self.sensitivity, 0.12)
                if rms > threshold:
                    now = time.time()
                    buffer_times.append(now)
                    # Remove old events
                    buffer_times = [t for t in buffer_times if now - t < 1.2]

                    if self.double_clap:
                        # detect two claps within 0.6s
                        if len(buffer_times) >= 2 and (buffer_times[-1] - buffer_times[-2]) < 0.6:
                            print('CLAP DETECTED')
                            self._on_clap_detected(kind='double', confidence=min(0.95, rms*5))
                            buffer_times = []
                    else:
                        # single clap
                        print('CLAP DETECTED')
                        self._on_clap_detected(kind='single', confidence=min(0.95, rms*5))
                        buffer_times = []

                time.sleep(0.01)
            except Exception:
                continue

        try:
            stream.stop()
            stream.close()
        except Exception:
            pass
        logger.info('ClapDetector stopped')

    def _on_clap_detected(self, kind='single', confidence=0.8):
        now = time.time()
        if now - self._last_activation < COOLDOWN_SECONDS:
            logger.debug('Clap detected but in cooldown; ignoring')
            return
        self._last_activation = now
        logger.info('[CLAP] Detected: %s | Confidence: %.2f', kind, confidence)
        if self.callback:
            try:
                self.callback(source='clap', kind=kind, confidence=confidence, timestamp=datetime.utcnow().isoformat())
            except Exception:
                logger.exception('Clap callback error')

    def start(self):
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._sd_loop, name='clap-detector', daemon=True)
        self._thread.start()
        logger.info('ClapDetector started')
        print('Clap Detector Started')

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=1)


# Module-level instance
detector = ClapDetector()


def start_clap_detector(callback=None, sensitivity='medium', double_clap=False):
    global detector
    if callback:
        detector.callback = callback
    detector.sensitivity = sensitivity
    detector.double_clap = double_clap
    detector.start()


def stop_clap_detector():
    global detector
    detector.stop()

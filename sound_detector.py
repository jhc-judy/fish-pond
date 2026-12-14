import sounddevice as sd
import numpy as np
import time
from queue import Queue, Empty

class SoundDetector:

	def __init__(self):
		self.min_threshold = 0.015
		self.sensitivity = 2.5
		self.dead_zone = 0.1
		self.cooldown = 0.4
		self.last_trigger = 0

		self.calibration_duration = 5.0
		self.calibration_start = None
		self.calibration_samples = []
		self.baseline = None

		self.events = Queue(maxsize=1)

		self.stream = sd.InputStream(
			device=2,
			channels=2,
			samplerate=48000,
			blocksize=4800,
			callback=self.callback
		)
	def callback(self, indata, frames, time_info, status):
		levels = np.sqrt(np.mean(indata ** 2, axis=0))
		now = time.monotonic()

		#Initial baseline noise calibration
		if self.baseline is None:
			self.calibration_samples.append(levels)

			if now - self.calibration_start >= self.calibration_duration:
				self.baseline = np.median(
					self.calibration_samples, axis=0
				)
				
				print("Calibration complete:", self.baseline)
			return

		#Adaptive threshold for each microphone
		thresholds = np.maximum(
			self.baseline * self.sensitivity,
			self.min_threshold
		)

		detected = np.any(levels > thresholds)

		if not detected:
			#Slowly adapt to background noise
			self.baseline = (
				0.999 * self.baseline + 0.001 * levels
			)
			return

		left, right = np.maximum(
			levels - self.baseline, 0
		)

		intensity = max(left, right)
		direction = (right - left) / (right + left + 1e-8)

		if abs(direction) < self.dead_zone:
			direction = 0.0

		if now - self.last_trigger >= self.cooldown:
			self.last_trigger = now

			if self.events.empty():
				self.events.put_nowait({
					"intensity": float(intensity),
					"direction": float(direction)
				})

	def get_event(self):
		try:
			return self.events.get_nowait()
		except Empty:
			return None

	def start(self):
		print("Calibrating microphones for 5 seconds...")
		self.calibration_start = time.monotonic()
		self.stream.start()

	def stop(self):
		self.stream.stop()
		self.stream.close()

import serial
import json
import threading
from queue import Queue, Empty, Full


class SoundDetector:
	
	def __init__(self):
		self.port = "/dev/ttyUSB0"
		self.baud = 115200
		self.events = Queue(maxsize=1)
		self.running = False
		self.ser = None
		self.thread = None

	def start(self):
		self.ser = serial.Serial(
			self.port,
			self.baud,
			timeout=0.2
		)

		self.running = True
		self.thread = threading.Thread(
			target=self.read_serial,
			daemon=True
		)
		self.thread.start()

		print("ESP32 microphones connected")

	def read_serial(self):
		while self.running:
			try:
				line = self.ser.readline().decode(
					"utf-8", errors="ignore"
				).strip()

				if not line:
					continue

				data = json.loads(line)

				event = {
					"intensity": float(data["intensity"]),
					"direction": float(data["direction"])
				}

				try:
					self.events.put_nowait(event)
				except Full:
					pass

			except (ValueError, KeyError, TypeError):
				continue
			except serial.SerialException:
				break

	def get_event(self):
		try:
			return self.events.get_nowait()
		except Empty:
			return None

	def stop(self):
		self.running = False

		if self.thread:
			self.thread.join()

		if self.ser:
			self.ser.close()

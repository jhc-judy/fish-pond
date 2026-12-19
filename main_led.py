import pygame
from PIL import Image
from rgbmatrix import RGBMatrix, RGBMatrixOptions
from pond import Pond
import random
from sound_detector_serial import SoundDetector

WIDTH = 64
HEIGHT = 32
FPS = 60

def main():
	pygame.init()

	options = RGBMatrixOptions()
	options.rows = HEIGHT
	options.cols = WIDTH
	options.chain_length = 1
	options.parallel = 1
	options.hardware_mapping = "adafruit-hat"
	options.gpio_slowdown = 2
	options.brightness = 20
	options.pwm_bits = 9

	detector = SoundDetector()
	detector.start()

	matrix = RGBMatrix(options=options)
	canvas = matrix.CreateFrameCanvas()
	
	surface = pygame.Surface((WIDTH, HEIGHT))
	clock = pygame.time.Clock()

	pond = Pond(width=WIDTH, height=HEIGHT)

	try:
		while True:
			dt = clock.tick(FPS) / 1000.0
			
			sound_event = detector.get_event()

			if sound_event is not None:
				direction = sound_event["direction"]
				intensity = sound_event["intensity"]

				x = (direction + 1) / 2 * (WIDTH - 1)
				y = random.uniform(4, HEIGHT - 5)

				strength = max(0.25, min(1.0, intensity / 0.15))

				pond.trigger_sound(
					position=pygame.Vector2(x,y),
					strength=strength
				)

				print(direction, intensity)

			pond.update(
				dt=dt,
				visitor_position=pygame.Vector2(-100, -100)
			)

			pond.draw(surface)

			image = Image.frombytes(
				"RGB",
				(WIDTH, HEIGHT),
				pygame.image.tostring(surface, "RGB")
			)

			canvas.SetImage(image)
			canvas = matrix.SwapOnVSync(canvas)

	except KeyboardInterrupt:
		pass

	finally:
		detector.stop()
		matrix.Clear()
		pygame.quit()

if __name__ == "__main__":
	main()

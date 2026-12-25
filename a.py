import time
import cv2
import numpy as np
import pygame

VIDEO_PATH = "eyes.mp4"
WIDTH = 160
COLOR_BOOST = 1.4
BRIGHTNESS = 1.2
COLOR_MODE = "TRUE"
ASCII_CHARS = " .:-=+*#%@"

INTRO_TEXT_1 = "Lost in Her Eyes..."
INTRO_TEXT_2 = "When Code Meets Love"
INTRO_DURATION = 3.0

pygame.init()
info = pygame.display.Info()
screen_w, screen_h = info.current_w, info.current_h

screen = pygame.display.set_mode((screen_w, screen_h), pygame.FULLSCREEN)
pygame.display.set_caption("Colorful ASCII Video Player")
clock = pygame.time.Clock()

cap = cv2.VideoCapture(VIDEO_PATH)
base_fps = cap.get(cv2.CAP_PROP_FPS) or 30

ret, frame = cap.read()
if not ret:
  print("Error: Video open nahi hui! File name 'eyes.mp4' check karein.")
  exit()

h, w, _ = frame.shape
aspect_ratio = h / w
HEIGHT = int(WIDTH * aspect_ratio * 0.55)

scale = min(screen_w / (WIDTH * 0.65), screen_h / HEIGHT)
FONT_SIZE = max(8, int(scale))
char_w = FONT_SIZE * 0.65
char_h = FONT_SIZE

offset_x = int((screen_w - WIDTH * char_w) / 2)
offset_y = int((screen_h - HEIGHT * char_h) / 2)

font = pygame.font.SysFont("consolas", FONT_SIZE, bold=True)
intro_font_main = pygame.font.SysFont("georgia", 54, bold=True)
intro_font_sub = pygame.font.SysFont("consolas", 26, italic=True)


def enhance_colors(img):
  hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
  hsv[:, :, 1] = np.clip(hsv[:, :, 1] * COLOR_BOOST, 0, 255)
  hsv[:, :, 2] = np.clip(hsv[:, :, 2] * BRIGHTNESS, 0, 255)
  enhanced_bgr = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
  return cv2.cvtColor(enhanced_bgr, cv2.COLOR_BGR2RGB)


def get_neon_color(brightness):
  r = int(np.clip(brightness * 1.1, 40, 255))
  g = int(np.clip(255 - brightness * 0.8, 30, 220))
  b = 255
  return (r, g, b)


running = True
start_time = time.time()

while running:
  elapsed = time.time() - start_time
  for event in pygame.event.get():
    if event.type == pygame.QUIT:
      running = False
    elif event.type == pygame.KEYDOWN:
      if event.key == pygame.K_ESCAPE:
        running = False

  if elapsed < INTRO_DURATION:
    screen.fill((0, 0, 0))
    alpha = int(min(255, (elapsed / 1.0) * 255))
    text1 = intro_font_main.render(INTRO_TEXT_1, True, (255, 105, 180))
    text2 = intro_font_sub.render(INTRO_TEXT_2, True, (220, 220, 220))
    text1.set_alpha(alpha)
    text2.set_alpha(alpha)
    screen.blit(
        text1, text1.get_rect(center=(screen_w // 2, screen_h // 2 - 25))
    )
    screen.blit(
        text2, text2.get_rect(center=(screen_w // 2, screen_h // 2 + 35))
    )
    pygame.display.flip()
    clock.tick(60)
    continue
  else:
    break

video_start_time = time.time()
paused = False

while running:
  for event in pygame.event.get():
    if event.type == pygame.QUIT:
      running = False
    elif event.type == pygame.KEYDOWN:
      if event.key == pygame.K_ESCAPE:
        running = False
      elif event.key == pygame.K_SPACE:
        paused = not paused
      elif event.key == pygame.K_r:
        cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        video_start_time = time.time()
      elif event.key == pygame.K_m:
        COLOR_MODE = "NEON" if COLOR_MODE == "TRUE" else "TRUE"

  if paused:
    clock.tick(15)
    continue

  video_elapsed = time.time() - video_start_time
  cycle_pos = int(video_elapsed // 4) % 2
  current_fps = base_fps if cycle_pos == 0 else base_fps * 2.5

  ret, frame = cap.read()
  if not ret:
    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
    continue

  small_frame = cv2.resize(frame, (WIDTH, HEIGHT))
  rgb_frame = enhance_colors(small_frame)
  gray = cv2.cvtColor(small_frame, cv2.COLOR_BGR2GRAY)
  indices = (gray / 255.0 * (len(ASCII_CHARS) - 1)).astype(int)

  screen.fill((0, 0, 0))

  for y in range(HEIGHT):
    y_pos = offset_y + int(y * char_h)
    for x in range(WIDTH):
      char_idx = indices[y, x]
      if char_idx == 0:
        continue

      ch = ASCII_CHARS[char_idx]
      color = (
          tuple(int(c) for c in rgb_frame[y, x])
          if COLOR_MODE == "TRUE"
          else get_neon_color(gray[y, x])
      )
      text_surface = font.render(ch, True, color)
      screen.blit(text_surface, (offset_x + int(x * char_w), y_pos))

  pygame.display.flip()
  clock.tick(current_fps)

cap.release()
pygame.quit()
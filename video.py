import sys
import cv2
import numpy as np

# --- CONFIGURATION ---
VIDEO_PATH = sys.argv[1] if len(sys.argv) > 1 else 'input.mp4'  # usage: python video.py my_video.mp4
OUTPUT_FILE = 'include/frames_data.h'
WIDTH = 128
HEIGHT = 64
FRAME_DELAY = 80
START_SECOND = 43
DURATION = 60

def floyd_steinberg_light(gray_img):
    """Light Floyd-Steinberg - subtle gradients"""
    img = gray_img.astype(np.float32)
    h, w = img.shape

    for y in range(h):
        for x in range(w):
            old = img[y, x]
            new = 255.0 if old > 127 else 0.0
            img[y, x] = new
            error = old - new

            if x + 1 < w:
                img[y, x + 1] += error * 7 / 16
            if y + 1 < h:
                if x > 0:
                    img[y + 1, x - 1] += error * 3 / 16
                img[y + 1, x] += error * 5 / 16

    return np.clip(img, 0, 255).astype(np.uint8)

def convert_video():
    cap = cv2.VideoCapture(VIDEO_PATH)
    fps = cap.get(cv2.CAP_PROP_FPS)
    print(f"Video FPS: {fps}")

    cap.set(cv2.CAP_PROP_POS_MSEC, START_SECOND * 1000)

    clahe = cv2.createCLAHE(clipLimit=4.0, tileGridSize=(4,4))

    frames_list = []
    frame_counter = 0

    print(f"Capturing {DURATION} seconds...")

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        if len(frames_list) >= 700:
            break

        if frame_counter % 2 != 0:
            frame_counter += 1
            continue
        frame_counter += 1

        # 1. Resize
        frame_res = cv2.resize(frame, (WIDTH, HEIGHT), interpolation=cv2.INTER_LANCZOS4)

        # 2. Grayscale
        gray = cv2.cvtColor(frame_res, cv2.COLOR_BGR2GRAY)

        # 3. CLAHE
        enhanced = clahe.apply(gray)

        # 4. Otsu first
        _, binary = cv2.threshold(enhanced, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

        # 5. Light Floyd-Steinberg on top for subtle gradients
        binary = floyd_steinberg_light(binary)

        # Pack bits
        flat = binary.flatten()
        byte_array = []
        for i in range(0, len(flat), 8):
            byte_val = 0
            for bit in range(8):
                if flat[i + bit] > 0:
                    byte_val |= (1 << (7 - bit))
            byte_array.append(f"0x{byte_val:02x}")

        frames_list.append(byte_array)

    cap.release()

    num_frames = len(frames_list)
    bytes_per_frame = (WIDTH * HEIGHT) // 8

    print(f"Writing {num_frames} frames...")

    with open(OUTPUT_FILE, 'w') as f:
        f.write("#pragma once\n\n")
        f.write(f"#define FRAME_WIDTH {WIDTH}\n")
        f.write(f"#define FRAME_HEIGHT {HEIGHT}\n")
        f.write(f"#define FRAME_DELAY {FRAME_DELAY}\n")
        f.write(f"#define NUM_FRAMES {num_frames}\n\n")

        f.write(f"const unsigned char frames[{num_frames}][{bytes_per_frame}] PROGMEM = {{\n")

        for i, frame_bytes in enumerate(frames_list):
            f.write(f"  {{ // Frame {i}\n    ")
            lines = []
            for j in range(0, len(frame_bytes), 16):
                lines.append(", ".join(frame_bytes[j:j+16]))
            f.write(",\n    ".join(lines))

            if i < num_frames - 1:
                f.write("\n  },\n")
            else:
                f.write("\n  }\n")

        f.write("};\n")

    print(f"Done! {num_frames} frames - CLAHE + Otsu + Light Floyd-Steinberg")

if __name__ == "__main__":
    convert_video()

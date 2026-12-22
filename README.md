# OLED Video Animation on ESP8266

Play a short video on a **128x64 SSD1306 OLED** driven by an **ESP8266** (NodeMCU / Wemos D1 style). A Python script converts any video into 1-bit frames stored in flash (PROGMEM); the firmware loops through them with Adafruit's SSD1306 library.

![Demo animation as it appears on the OLED](docs/demo.gif)

*The GIF above is rendered directly from `include/frames_data.h` (every 4th frame), so it shows exactly what the display receives.*

## How it works

```text
video.mp4 --video.py--> include/frames_data.h --PlatformIO--> ESP8266 flash --I2C--> SSD1306 OLED
 (OpenCV)   resize 128x64, CLAHE, Otsu threshold,       700 frames x 1024 bytes      drawBitmap() per frame
            light Floyd-Steinberg dithering             (1 bit per pixel)
```

- **Why 1 bit per pixel:** the OLED is monochrome, so 128 x 64 / 8 = 1024 bytes per frame. 700 frames is about 700 KB of data; the finished firmware uses about 996 KB, roughly 95 % of the 1 MB program space on a standard NodeMCU layout (verified with `pio run`).
- **Why PROGMEM:** frames live in flash instead of the ~80 KB of RAM. `drawBitmap()` reads them straight from flash.
- **Why dithering:** thresholding alone looks harsh; a light Floyd-Steinberg pass keeps subtle gradients on a 1-bit display.

## Hardware

| OLED pin | ESP8266 (NodeMCU) | Note |
| --- | --- | --- |
| VCC | 3V3 | 3.3 V supply |
| GND | GND | |
| SDA | D2 (GPIO4) | I2C data |
| SCL | D1 (GPIO5) | I2C clock |

I2C address `0x3C` (the common default for SSD1306 modules). Pull-ups are usually on the OLED module; add 4.7 k to 3V3 if the display is unstable with long wires.

## Quick start

```bash
# 1. Convert a video (the repo ships with a ready-made include/frames_data.h, so this step is optional)
pip install -r requirements.txt
python video.py my_video.mp4        # writes include/frames_data.h

# 2. Build and flash
pio run -t upload
pio device monitor
```

Tune playback in `video.py`: `START_SECOND`, `DURATION`, `FRAME_DELAY` (ms per frame). The frame cap is 700 frames to stay inside ESP8266 flash.

## Project layout

| Path | Purpose |
| --- | --- |
| `src/main.cpp` | Firmware: init OLED, loop over frames |
| `include/frames_data.h` | Generated frame data (PROGMEM) |
| `video.py` | Video to 1-bit frame converter |
| `platformio.ini` | Board and library config (`nodemcuv2`) |
| `docs/demo.gif` | Preview of the animation |

## Troubleshooting

- **Blank display:** check wiring, then run an I2C scanner; the address should be `0x3C`.
- **"OLED not found" on serial:** wrong address or SDA/SCL swapped.
- **Animation too fast or slow:** change `FRAME_DELAY` in `video.py` and re-run it.
- **Not enough flash:** lower `DURATION` or the frame cap in `video.py` (the shipped animation is already near the limit).

## License

MIT. See [LICENSE](LICENSE).

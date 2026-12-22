#include <Arduino.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <Wire.h>
#include "frames_data.h"

#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
#define OLED_RESET -1
#define OLED_ADDR 0x3C

Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, OLED_RESET);

void setup() {
  Serial.begin(115200);
  // ESP8266 I2C pins: SDA=D2(GPIO4), SCL=D1(GPIO5)
  Wire.begin(4, 5);

  if (!display.begin(SSD1306_SWITCHCAPVCC, OLED_ADDR)) {
    Serial.println(F("OLED not found"));
    while (true);
  }
  display.clearDisplay();
}

int frame = 0;

void loop() {
  display.fillScreen(BLACK);

  // Draw at full 128x64
  display.drawBitmap(0, 0, frames[frame], FRAME_WIDTH, FRAME_HEIGHT, WHITE);
  display.display();

  frame = (frame + 1) % NUM_FRAMES;
  delay(FRAME_DELAY);
}

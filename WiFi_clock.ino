#include <WiFi.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include "time.h"

// Enter your 2.4 GHz Wi-Fi credentials
const char* WIFI_SSID = "WIFI NAME";
const char* WIFI_PASS = "WIFI PASSWORD";

// Automatic timezone + Daylight Saving Time string
// Central:  "CST6CDT,M3.2.0,M11.1.0"
// Eastern:  "EST5EDT,M3.2.0,M11.1.0"
// Mountain: "MST7MDT,M3.2.0,M11.1.0"
// Pacific:  "PST8PDT,M3.2.0,M11.1.0"
const char* TZ_INFO = "CST6CDT,M3.2.0,M11.1.0";

#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
#define OLED_ADDR 0x3C

Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, -1);

void showStatus(const char* line1, const char* line2 = "") {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(0, 16);
  display.println(line1);
  display.setCursor(0, 32);
  display.println(line2);
  display.display();
}

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22); // SDA = GPIO21, SCL = GPIO22

  if (!display.begin(SSD1306_SWITCHCAPVCC, OLED_ADDR)) {
    Serial.println("OLED not found! Check 3V3, GND, GPIO21, GPIO22.");
    while (true) delay(100);
  }

  showStatus("Connecting Wi-Fi...", WIFI_SSID);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  while (WiFi.status() != WL_CONNECTED) {
    delay(300);
    Serial.print(".");
  }
  Serial.println("\nWi-Fi connected.");

  showStatus("Syncing time...");
  configTzTime(TZ_INFO, "pool.ntp.org", "time.nist.gov");

  struct tm timeinfo;
  while (!getLocalTime(&timeinfo)) {
    delay(500);
    Serial.println("Waiting for NTP sync...");
  }
  Serial.println("Time synced!");
}

void loop() {
  struct tm timeinfo;
  if (getLocalTime(&timeinfo)) {
    char timeBuf[16];
    char dateBuf[20];
    char ampm[4];

    strftime(timeBuf, sizeof(timeBuf), "%I:%M:%S", &timeinfo); // 12-hour format
    strftime(dateBuf, sizeof(dateBuf), "%a %b %d %Y", &timeinfo);
    strftime(ampm, sizeof(ampm), "%p", &timeinfo);

    display.clearDisplay();
    display.setTextColor(SSD1306_WHITE);

    display.setTextSize(1);
    display.setCursor(19, 6);
    display.println(dateBuf);

    display.setTextSize(2);
    display.setCursor(4, 28);
    display.print(timeBuf);

    display.setTextSize(1);
    display.setCursor(106, 35);
    display.print(ampm);

    display.display();
  }
  delay(250);
}
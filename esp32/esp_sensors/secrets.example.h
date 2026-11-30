// Kopiraj to datoteko v secrets.h in vpiši svoje podatke.
// secrets.h je v .gitignore, zato gesla ne pridejo na GitHub.
#pragma once

const char* WIFI_SSID = "IME_OMREZJA";
const char* WIFI_PASS = "GESLO";

// Raspberry Pi mora imeti statični IP naslov (glej docs/raziskava.md, poglavje Povezljivost).
const char* PI_URL = "http://192.168.1.100:5000/sensors";

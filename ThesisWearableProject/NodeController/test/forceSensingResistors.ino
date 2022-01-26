#include <Arduino.h>
#include <stdlib.h>
#include <MuxShield.h>

MuxShield muxShield;



void printFSR() {
    int linesCount = 16;
    for (int index = 0; index < linesCount; index++) {
        int result = muxShield.analogReadMS(3, index);
        Serial.print(result);
        if (index != linesCount-1) {
            Serial.print(",");
        }
    }

}

void setup(){
    Serial.begin(115200);
    while (!Serial);

    muxShield.setMode(2, ANALOG_IN);
    muxShield.setMode(3, ANALOG_IN);
}

void loop() {

    printFSR();

    Serial.println();
}
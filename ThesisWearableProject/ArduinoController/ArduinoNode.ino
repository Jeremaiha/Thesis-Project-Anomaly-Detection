#include <Arduino.h>

byte ledPin =13;

struct DataFrame {
    int accelerometer[3] = {0}; // (x, y, z)
    int piezoElectric = 0;
    int forceSensingResistors[2] = {0};

    void loadSample() {
        // accelerometer[0] = analogRead(A0);
        // accelerometer[1] = analogRead(A1);
        // accelerometer[2] = analogRead(A2);
        forceSensingResistors[0] = analogRead(A0);
        forceSensingResistors[1] = analogRead(A3);
        piezoElectric = analogRead(A5);
    }
    


    String toString() {
        String result = "";
        for (int index = 0; index < 3; index++)
            result = result + String(accelerometer[index]) + String(",");
        for (int index = 0; index < 2; index++)
            result = result + String(forceSensingResistors[index]) + String(",");
        result = result + String(piezoElectric);
        return result;
    }
};

void setup() {
    Serial.begin(115200);
    // while(!Serial);

    pinMode(ledPin, OUTPUT);
    pinMode(A5, INPUT);
}

void loop() {
    delay(500);
    // digitalWrite(ledPin, LOW);
    delay(500);
    digitalWrite(ledPin, HIGH);

    DataFrame data;
    data.loadSample();
    Serial.println(data.toString());
}
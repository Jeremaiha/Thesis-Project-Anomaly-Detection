#include <Arduino.h>
#include <stdlib.h>

int analogPin = A0; 

void printValue() {
    int value = analogRead(analogPin);
    Serial.println(value);
//    Serial.println();

}

void setup(){
    Serial.begin(9600);
    while (!Serial);
    
     
}

void loop() {

    printValue();

//    Serial.println();
}
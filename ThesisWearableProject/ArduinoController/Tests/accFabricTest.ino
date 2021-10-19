#include <Arduino.h>
#include <stdlib.h>

int analogPinX = A0; 
int analogPinY = A2; 
int analogPinZ = A4; 

void printValue() {
    int valueX = analogRead(analogPinX);
    int valueY = analogRead(analogPinY);
    int valueZ = analogRead(analogPinZ);
    Serial.print(valueX);
    Serial.print(",");
    Serial.print(valueY);
    Serial.print(",");
    Serial.println(valueZ);
    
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
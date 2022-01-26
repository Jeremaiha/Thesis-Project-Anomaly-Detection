#include "SensorsService.h"


uint16_t SensorsService::readAnalog(int outputPin)
{   
    uint16_t result = (uint16_t)analogRead(outputPin);
    return result;
}

SensorsService::SensorsService() {
    recordHeader = NULL;
    analogReadResolution(10);
}

// Public

void SensorsService::read(SensorsData & sensorsData){
    noInterrupts();
    // Timestamps
    sensorsData.timestampSeconds = now();
    // sensorsData.timestampMillis = millis();
    sensorsData.timestampMicros = micros();
    
    // Accelerometer
    for (uint8_t index = 0; index < 3; index++)
    {        
        sensorsData.accelerometer[index] = readAnalog(AnalogAccelerometerInputPins[index]);
    }

    // Piezo
    sensorsData.piezo = readAnalog(AnalogPiezoInputPins[0]);

    // FSR
    for (uint8_t index = 0; index < WearableFSRCount; index++)
    {        
        sensorsData.fsrs[index] = readAnalog(AnalongFsrInputPins[index]);
    }
    interrupts();    
}

SensorsService::~SensorsService() { }
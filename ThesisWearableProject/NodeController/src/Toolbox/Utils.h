#pragma once
#include <Arduino.h>


const byte Fsr_Count = 8;
const byte Accelerometer_Dim = 3;

struct SensorsData
{
    uint16_t piezo;    
    uint16_t accelerometer[Accelerometer_Dim];
    uint16_t fsrs[Fsr_Count];

    long timestampSeconds;
    unsigned long timestampMicros;

    SensorsData() { } // Empty for a reason of less computability.

    SensorsData(const SensorsData& other) {
        deep_copy(other);
    }

    const SensorsData &operator=(const SensorsData &other) {
        deep_copy(other);
        return *this;
    }

    void deep_copy(const SensorsData& other) {
        this->piezo = other.piezo;
        this->timestampSeconds = other.timestampSeconds;
        this->timestampMicros = other.timestampMicros;

        for (byte index = 0; index < Accelerometer_Dim; index++) {
            this->accelerometer[index] = other.accelerometer[index];
        }

        for (byte index = 0; index < Fsr_Count; index++) {
            this->fsrs[index] = other.fsrs[index];
        }
    }

};

String SensorsDataToString(SensorsData sensorsData);

char * StrToCharArr(String input);

time_t getTeensy3Time();


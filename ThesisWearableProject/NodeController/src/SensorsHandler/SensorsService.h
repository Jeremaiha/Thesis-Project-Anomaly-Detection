#ifndef SENSORSSERVICE_H
#define SENSORSSERVICE_H

#include "../Toolbox/Utils.h"
#include <TimeLib.h>



class SensorsService {

private:
    char * recordHeader;
    const uint8_t AnalongFsrInputPins[16] = { A9, A8, A7, A6, A5, A4, A1, A0, A3, A2, A17, A16 };
    // const uint8_t AnalongFsrInputPins[16] = { A9, A8, A7, A6, A5, A4, A1, A0, A22, A3, A2, A20, A19, A18, A17, A16 };
    const uint8_t AnalogAccelerometerInputPins[3] = { A14, A12, A13 };
    const uint8_t AnalogPiezoInputPins[1] = { A15 };

    // static const uint16_t BUFFER_SIZE = 256;

    uint16_t readAnalog(int outputPin);

public:
    const byte WearableFSRCount = 16;

    SensorsService();

    char * getHeader();
    void read(SensorsData & sensorsData);

    ~SensorsService();
};

#endif

#ifndef DMAHANDLER_H
#define DMAHANDLER_H

#include "Utils.h"
#include <ADC.h>
#include <DMAChannel.h>
#include <AnalogBufferDMA.h>

#define DMA_BUFFER_SIZE 8


class DMAHandler {

private:
    DMAHandler();
    ~DMAHandler();
    static DMAHandler* instance;

    DMAHandler(const DMAHandler &dmaHandler);
    const DMAHandler &operator=(const DMAHandler &dmaHandler);

    // ChannelsCfg order must be {CH1, CH2, CH3, CH0 }, adcbuffer output will be CH0, CH1, CH2, CH3
    // Order must be {Second . . . . . . . . First} no matter the number of channels used.


public:
    
    static void setup(); // TODO: should allow once
        
    static DMAHandler* shared() {
        if (instance == 0) {
            instance = new DMAHandler();
        }
        return instance;
    }

    static volatile void saveAdcBufferToStorage(SensorsData &storage);
    static volatile void sampleToStorage(SensorsData &storage);
};

#endif
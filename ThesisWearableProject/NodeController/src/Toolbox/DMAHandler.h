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

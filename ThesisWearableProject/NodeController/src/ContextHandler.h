#ifndef CONTEXTHANDLER_H
#define CONTEXTHANDLER_H

#include "SDHandler/SDManager.h"
#include "CacheHandler/CacheManager.h"
#include "CacheHandler/CacheHandler.h"
#include "Toolbox/TimeHandler.h"
#include "Toolbox/DMAHandler.h"
#include "Buffer/BufferedSerial.h"
#include "Buffer/ByteBuffer.h"



class ContextHandler {

private:
    DMAHandler* dmaHandler;
    TimeHandler timeHandler;
    SDManager sdManager;
    CacheManager cacheManager;
    uint32_t index = 0;
    IntervalTimer PIT_readSensors;
    IntervalTimer PIT_sdWrite;
    IntervalTimer PIT_serialWrite;
    IntervalTimer PIT_blink;
public:
    ContextHandler();

    void setup();
    void loop();

    static void staticBlinkLed();

    static void staticReadSensorsInterrupt();
    static void staticWriteSDInterrupt();
    static void staticWriteSerialInterrupt();

    ~ContextHandler();
};

#endif
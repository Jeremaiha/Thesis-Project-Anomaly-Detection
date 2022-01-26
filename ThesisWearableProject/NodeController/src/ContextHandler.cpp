#include "ContextHandler.h"


byte sanityBlinkLed = 13;
static unsigned long TimeInSec = 0;
const uint16_t BUFFER_SIZE = 1024;
BufferedSerial serial = BufferedSerial(BUFFER_SIZE , BUFFER_SIZE);
ByteBuffer send_buffer;

// Public

ContextHandler::ContextHandler() {
    // while(!Serial);
    Serial.begin(115200);
    // Serial.begin(2000000);
    dmaHandler = DMAHandler::shared();
}

void ContextHandler::staticReadSensorsInterrupt() {
    static unsigned long counter = 0;
    noInterrupts();

    // Logger::shared()->log("did readSensorsInterrupt from PIT");
    SensorsData currentStorage = CacheHandler::requestStorageRef();
    DMAHandler::sampleToStorage(currentStorage);
    
    currentStorage.timestampSeconds = TimeInSec;
    currentStorage.timestampMicros = counter;
    
    CacheHandler::saveToCache(currentStorage);
    
    // update buffer with storage
    send_buffer.putInt(currentStorage.piezo);
    for (int index = 0; index < 8; index++) {        
        send_buffer.putInt(currentStorage.fsrs[index]);
    }
    // 
    if (counter > UINT64_MAX - 2) {
        counter = 0;
    }
    counter++;
    interrupts();
}

void ContextHandler::staticWriteSDInterrupt() {
    noInterrupts();
    SensorsData* storage = CacheHandler::getSensorsBatchRead();
    if (storage != NULL) {
        // Write if data available
        SDManager::tryWrite(storage, CacheHandler::STACK_CAPACITY);       
    }

    interrupts();
}

void ContextHandler::staticWriteSerialInterrupt() {
    noInterrupts();

    if (!serial.isBusySending()) {
        serial.sendSerialPacket(&send_buffer);
    }

    interrupts();
}

void ContextHandler::staticBlinkLed() {
    static bool state = true;
    state = !state;
    digitalWriteFast(sanityBlinkLed, state ? HIGH : LOW);
}

void ContextHandler::setup() {
    serial.init(0, 115200);
    send_buffer.init(BUFFER_SIZE);

    pinMode(sanityBlinkLed, OUTPUT);
    DMAHandler::setup();
    timeHandler.setup();
    sdManager.setup();
    CacheHandler::shared()->setup();

    PIT_readSensors.begin(staticReadSensorsInterrupt, 125);
    PIT_sdWrite.begin(staticWriteSDInterrupt, 500);
    PIT_serialWrite.begin(staticWriteSerialInterrupt, 500);
    PIT_blink.begin(staticBlinkLed, 500000); // half second
}

void ContextHandler::loop() {
    serial.update();

    timeHandler.loop();
    sdManager.loop();
    
    noInterrupts();
    TimeInSec = now();
    interrupts();
    return;
}

ContextHandler::~ContextHandler() {
    free(logger);
}

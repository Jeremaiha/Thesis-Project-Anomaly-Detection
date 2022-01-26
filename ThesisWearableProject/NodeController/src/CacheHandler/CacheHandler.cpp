#include "CacheHandler.h"

static int16_t cacheIndex;
static SensorsData * cache;

void CacheHandler::setup() {
    cache = new SensorsData[STACK_CAPACITY];
    cacheIndex = 0;
}

void CacheHandler::saveToCache(SensorsData& sensorsData) {
    if (cacheIndex >= STACK_CAPACITY) {
        // Serial.println("Cache is full...");
        return;
    }
    cache[cacheIndex] = sensorsData;
    cacheIndex++;
}

SensorsData& CacheHandler::requestStorageRef() {
    return cache[cacheIndex];
}

SensorsData* CacheHandler::getSensorsBatchRead() {
    if (cacheIndex >= STACK_CAPACITY) {
        cacheIndex = 0;
        return cache;
    }

    return NULL;
}
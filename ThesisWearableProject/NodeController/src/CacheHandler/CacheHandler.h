#ifndef CACHEHANDLER_H
#define CACHEHANDLER_H

#pragma once

#include "../Toolbox/Utils.h"


class CacheHandler {

private:
    CacheHandler(){}
    static CacheHandler* instance;

public:
    static const uint16_t STACK_CAPACITY = 512;
    static CacheHandler* shared() {
        if (instance == 0) {
            instance = new CacheHandler();
        }
        return instance;
    }
    static void setup();
    static void saveToCache(SensorsData& sensorsData);
    static SensorsData& requestStorageRef();
    static SensorsData* getSensorsBatchRead();

};

#endif

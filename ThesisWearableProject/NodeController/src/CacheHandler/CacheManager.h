#ifndef CACHEMANAGER_H
#define CACHEMANAGER_H

// #include "../Toolbox/Utils.h"
#include "../Toolbox/DMAHandler.h"

using namespace std;


class CacheManager {

private:
    
    const byte MAX_STACKS = 5;
    SensorsData *storageStacks;
    byte storageIndex;
    uint16_t currentStackIndex;
    bool isStackAvailable;

    inline void updateNextStackIndex();
public:
    static const uint16_t STACK_CAPACITY = 512;
    CacheManager();    
    
    void updateCacheIndexes();
    int16_t getCurrentStackIndex();
    SensorsData * requestDataStack();

};


#endif
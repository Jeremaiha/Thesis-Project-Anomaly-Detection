#include "CacheManager.h"


// Private

inline void CacheManager::updateNextStackIndex() {
    storageIndex = (storageIndex + 1)%MAX_STACKS;
}

// Public

CacheManager::CacheManager() {
    isStackAvailable = false;
    currentStackIndex = 0;
    storageIndex = 0;    
    storageStacks = new SensorsData[MAX_STACKS*STACK_CAPACITY];
}

void CacheManager::updateCacheIndexes() {
    if (currentStackIndex == STACK_CAPACITY) {
        updateNextStackIndex();
        currentStackIndex = 0;
        isStackAvailable = true;
    }
    currentStackIndex++;
}

int16_t CacheManager::getCurrentStackIndex() {
    return storageIndex * STACK_CAPACITY;
}

SensorsData * CacheManager::requestDataStack() {
    if (!isStackAvailable) {
        return NULL;
    }
    isStackAvailable = false;
    
    return &storageStacks[(storageIndex-1)*STACK_CAPACITY]; // <- the previous stack (that is not being written atm)
}

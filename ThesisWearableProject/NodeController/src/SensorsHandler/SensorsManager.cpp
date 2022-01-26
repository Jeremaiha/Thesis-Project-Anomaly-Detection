#include "SensorsManager.h"


SensorsManager::SensorsManager() {}

void SensorsManager::read(SensorsData & sensorsData) {
    ioService.read(sensorsData);
}

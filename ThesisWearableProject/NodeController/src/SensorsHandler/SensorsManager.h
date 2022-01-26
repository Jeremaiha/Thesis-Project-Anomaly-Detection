#ifndef SENSORSMANAGER_H
#define SENSORSMANAGER_H
 
#include "../SensorsHandler/SensorsService.h"
#include "../Toolbox/Utils.h"



class SensorsManager {

private:
    SensorsService ioService; // (Input / Output) service

public:
    SensorsManager();
    void read(SensorsData & sensorsData); // Notify user
};

#endif
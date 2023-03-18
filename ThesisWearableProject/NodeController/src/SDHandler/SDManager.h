#ifndef SDMANAGER_H
#define SDMANAGER_H
 
#include <SD.h>
#include <SPI.h>
#include <TeensyThreads.h>
#include "../Toolbox/Utils.h"
#include "../Toolbox/Runnable.h"
#include <typeinfo>

using namespace std;


class SDManager
{
private:    
    uint16_t countSDWrites;
    File currentFile;
    char *recordFileName;
    char *recordHeader;    

    void initializeSD(); 
    void clearSD();

public:
    SDManager();

    void setup();
    void loop();

    static void tryWrite(SensorsData* storage, uint16_t length);
    void save(SensorsData* storage, uint16_t length);
    void updateRecordCountIfNeeded();
};

#endif

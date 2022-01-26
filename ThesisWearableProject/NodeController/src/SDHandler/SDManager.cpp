#include "SDManager.h"
#include "../Toolbox/Utils.h"

// Public

Threads::Mutex* SD_Mutex = new Threads::Mutex();
static volatile uint64_t recordsCounter = 0;
static volatile uint16_t currentBatchCounter = 0;
static const uint16_t BatchCounterLimit = 1024;
static const uint16_t MaxRecords = UINT16_MAX;

static char * currentRecordFileName = NULL;

// Constructor
SDManager::SDManager()
{   
    countSDWrites = 0;
    recordFileName = NULL;
    recordHeader = NULL;
    writeHandlerList = NULL;
}

void SDManager::setup() {
    initializeSD();    
    updateRecordCountIfNeeded();
}

void SDManager::loop() {
    if (currentBatchCounter >= BatchCounterLimit) { // File has reached its limit
        currentBatchCounter = 0;
        updateRecordCountIfNeeded();
    }
}

void SDManager::initializeSD() {
    Serial.print("Initializing SD card...");

    if (!SD.begin(BUILTIN_SDCARD))
    {
        Serial.println("Could not initialize.");
        // SD.initErrorHalt();
    } else {
        Serial.println("Card initialized.");
    }
    SdVolume volume = SD.getVolume();
    Serial.println("Is volume available ?");
    Serial.println(volume.blocksPerCluster());
}

void SDManager::tryWrite(SensorsData* storage, uint16_t length) {
    if (storage == NULL) {
        return;
    }
    /*
    static WriteHandler *writeHandler = NULL;
    if (writeHandler != NULL) {
        free(writeHandler);
    } 
    writeHandler = new WriteHandler();
    
    writeHandler->setup(SD_Mutex, storage, length, currentRecordFileName);
    writeHandler->start();

    */
    int sizewritten = 0;
    File file = SD.open(currentRecordFileName, O_WRITE | O_CREAT);
    for (int16_t index = 0; index < length; index++) {
        sizewritten += file.write((byte *)&storage[index], sizeof(SensorsData));
    }
    file.close();    
    currentBatchCounter++;
}

void SDManager::updateRecordCountIfNeeded() {
    static int counterOfFiles = 1;

    if (recordsCounter == MaxRecords) {
        recordsCounter = 0;        
    }

    // if (currentRecordFileName != NULL) {
    //     free(currentRecordFileName);
    // }
    static bool shouldRenameRecord = true;
    if (shouldRenameRecord) {
        int recordsCounterCopy = counterOfFiles;
        String prefix = "vals_";
        String postfix = ".bin";
        String strResult = "";
        String recordCountStr = String(recordsCounterCopy, DEC);
        strResult = prefix + recordCountStr + postfix;
        currentRecordFileName = StrToCharArr(strResult);
        shouldRenameRecord = false;
    }
    // Test Required..
    int batchesLimitPerFile = 3;
    counterOfFiles += 1;
    if (counterOfFiles%batchesLimitPerFile == 0) {
        shouldRenameRecord = true;
    }
    if (counterOfFiles > INT32_MAX-batchesLimitPerFile) {
        counterOfFiles = 0;
    }
}

/*
    -   Led turns it's state because of PeriodicTimer set to 500000..
    -   every 'loop()' the recordsCounter gets to end and recreates the record, but why does it fuck it...
    -   
*/
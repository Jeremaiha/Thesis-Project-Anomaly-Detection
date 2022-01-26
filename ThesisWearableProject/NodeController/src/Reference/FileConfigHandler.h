#ifndef FILECONFIGHANDLER_H
#define FILECONFIGHANDLER_H

#include <SD.h>
#include <SPI.h>
#include <TeensyThreads.h>
#include "../Toolbox/Runnable.h"
#include "../Toolbox/Utils.h"
#include <functional>

using namespace std;

class MemorySanityHandler : public Runnable {
    private:
        std::thread *sdMemoryVerifierThread;
        std::function<void(void)> completionHandler;
    public:
        virtual ThreadSubtype typeName() { return memorySanity; }
        volatile boolean isMemoryValidForWrite;
        volatile boolean isRecordValidForWrite;
        char * currentRecordName;
        Threads::Mutex *sdMutex;

        MemorySanityHandler() {
            isMemoryValidForWrite = true;
            isRecordValidForWrite = true;
            currentRecordName = NULL;
            completionHandler = NULL;
        }

        void setup(char * fileRecordName) {
            currentRecordName = fileRecordName;
        }

        void start() {
            sdMemoryVerifierThread = new std::thread(&Runnable::runThread, this);
            sdMemoryVerifierThread->detach();
        }

        void start(function<void(void)> completion) {
            sdMemoryVerifierThread = new std::thread(&Runnable::runThread, this);
            sdMemoryVerifierThread->detach();
            completionHandler = completion;
        }

        void runTarget(void *arg) {
            Serial.println("Sanity) Did call me from thread - runTarget");
            MemorySanityHandler *memorySanityObject = static_cast<MemorySanityHandler *>(arg);
            // memorySanityObject->updateSdMemoryState();
            memorySanityObject->updateRecordMemoryState();
            memorySanityObject->~MemorySanityHandler();
        }

        void updateSdMemoryState() {
            SdVolume volume = SD.getVolume();
            uint32_t freeClusterCount = volume.freeClusterCount();

            float clusterSizeMB = 0.000512;
            float blocksPerClusterMulClusterSizeMB = clusterSizeMB * volume.blocksPerCluster();
            Serial.print("1 ?");            
            float totalSpace = volume.clusterCount() * blocksPerClusterMulClusterSizeMB;
            Serial.print("2 ?");
            uint32_t freeSpace = freeClusterCount * blocksPerClusterMulClusterSizeMB;
            Serial.print("3 ?");
            Serial.print("Total space on SD (MegaBytes): ");
            Serial.println(freeClusterCount);

            Serial.print("Free space on SD (MegaBytes): ");
            Serial.println(freeSpace);

            float freeSpaceThresholdScalar = 0.003;
            uint32_t SD_MEMORY_LIMIT = totalSpace * freeSpaceThresholdScalar;

            if (SD_MEMORY_LIMIT > freeSpace) {
                isMemoryValidForWrite = false;
                return;
            }
            
            isMemoryValidForWrite = true;
            
            Serial.print("isMemoryValidForWrite: ");
            Serial.println(isRecordValidForWrite);
        }

        void updateRecordMemoryState() {
            if (currentRecordName == NULL) {
                isRecordValidForWrite = false;
                return;
            }
        
            uint32_t FILE_SIZE_BYTE_LIMIT = 20000;// 500000000; // 500Mb
            File currentFile = SD.open(currentRecordName, O_WRITE | O_CREAT);
            isRecordValidForWrite = FILE_SIZE_BYTE_LIMIT > currentFile.size();
            currentFile.close();
            Serial.print("isRecordValidForWrite: ");
            Serial.println(isRecordValidForWrite);
        }

        ~MemorySanityHandler() {
            Serial.println("Sanity) Did destruct");
            sdMutex->unlock();
            free(sdMemoryVerifierThread);
        }

    };

class FileConfigHandler {

private:
    // -----
    const byte MAX_RECORDS = 128;
    bool isBinaryFormat;

    String prefix = "rec_";
    String postfix;

    long recordCount;
    char *recordFileName;
    char *recordHeader;
    const byte WearableFSRCount = 16;
    
    MemorySanityHandler *currentMemorySanityHandler;
    void updateRecordFileNameIfNeeded();
public:
    char RecordCountFileTag[13] = "RecCount.txt";

    FileConfigHandler(bool defaultFormat);
    void setup();
    void updateRecordCount(long recordCount);
    char * getRecordFileName();
    char * getRecordFile(long atIndex);
    long getRecordCount();
    char * getRecordFileHeader();
    
    static char * currentRecordName();

    MemorySanityHandler * getMemorySanityHandler();
    
    void loop();

};


#endif
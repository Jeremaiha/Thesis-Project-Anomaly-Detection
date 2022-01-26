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
    // ----
    class WriteHandler : public Runnable {
    private:
        std::thread *sdWriterThread;
        // linked-list with next..

    public:
        virtual ThreadSubtype typeName() { return sdWrite; }
        Threads::Mutex *sdMutex = NULL;
        SensorsData *storage = NULL;
        uint16_t storageCapacity = 512;
        char * recordFileName;
        WriteHandler* next;

        WriteHandler() { }

        void setup(Threads::Mutex *mutex, SensorsData * storageInput, uint16_t length, char * fileName) {
            next = NULL;
            sdWriterThread = NULL;
            sdMutex = mutex;
            storage = storageInput;
            storageCapacity = length;
            recordFileName = new char[strlen(fileName)+1];
            strcpy(recordFileName, fileName);
            this->state = READY; // ready 
        }

        void start() {            
            if (sdWriterThread == NULL) {
                sdWriterThread = new std::thread(&Runnable::runThread, this);
                sdWriterThread->detach();
                this->state = RUNNING;
            } else { sdWriterThread->detach(); }
        }

        void runTarget(void *arg) {
            // Serial.println("runTarget");
            WriteHandler *writeHandlerObj = static_cast<WriteHandler *>(arg);
            writeHandlerObj->execute();
            this->state = ENDED;
            // free(writeHandlerObj);
            // writeHandlerObj->~WriteHandler();
        }

        void execute() {
            File file = SD.open(recordFileName, O_WRITE | O_CREAT);
            for (int16_t index = 0; index < storageCapacity; index++) {
                file.write((byte *)&storage[index], sizeof(SensorsData));
            }
            file.close();
        }

        ~WriteHandler() {
            sdMutex->unlock();
            free(recordFileName);
            // free(storage);
            free(sdWriterThread);
        }
        // Display Specific Sensor before write..

        // Serial.println("****** storage values: *******");
        // SensorsData &sensorsData = storage[511];
        // for (uint8_t index = 0; index < 3; index++)
        // {
        //     Serial.println(sensorsData.accelerometer[index]);
        // }

        // // Piezo    
        // Serial.println(sensorsData.piezo);

        // // FSR
        // for (uint8_t index = 0; index < 16; index++)
        // {        
        //     Serial.println(sensorsData.fsrs[index]);
        // }
        // Serial.println("**************");

    };
    // ----
    WriteHandler* writeHandlerList;
    
    uint16_t countSDWrites;
    File currentFile;
    char *recordFileName;
    char *recordHeader;    

    void initializeSD(); 
    char * getRecordFileName();
    char * getRecordHeader();
    void clearSD();

    void generateDataRecord();
    String generateDataRecordName();

public:
    SDManager();

    void setup();
    void loop();

    static void tryWrite(SensorsData* storage, uint16_t length);
    void save(SensorsData* storage, uint16_t length);
    void updateRecordCountIfNeeded();
};

#endif
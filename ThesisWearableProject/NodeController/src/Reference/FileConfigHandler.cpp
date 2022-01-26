#include "FileConfigHandler.h"

static char * currentRecordFileName = NULL;
static int16_t sd_recordCount = 0;
// Public

FileConfigHandler::FileConfigHandler(bool defaultFormat)
{
    currentMemorySanityHandler = NULL;
    recordHeader = NULL;
    recordFileName = NULL;
    recordCount = 0;
    isBinaryFormat = defaultFormat;
    postfix = (isBinaryFormat) ? ".bin" : ".csv";
    // memorySanityHandler = new MemorySanityHandler();
}

void FileConfigHandler::setup() {
    Serial.println("File Config - Setup");
    Serial.println(getRecordFileName());
}

long FileConfigHandler::getRecordCount() {
    return this->recordCount;
}

void FileConfigHandler::updateRecordCount(long recordCount) {
    this->recordCount = recordCount;
}

char * FileConfigHandler::getRecordFile(long atIndex) {
    String strResult = "";
    String recordCountStr = String(atIndex, DEC);
    strResult = prefix + recordCountStr + postfix;
    char * result = StrToCharArr(strResult);
    return result;
}

char * FileConfigHandler::getRecordFileName(){
    if (recordFileName == NULL) {
    // May switch with call to 'getRecordFile()'
        String result = "";
        String recordCountStr = String(recordCount, DEC);
        result = prefix + recordCountStr + postfix;
        recordFileName = StrToCharArr(result);
    }

    return recordFileName;
}

char * FileConfigHandler::getRecordFileHeader() {
    if (recordHeader == NULL) {
        String result = "T-Sec, T-Millis, T-Micros, Piezo, x, y, z, ";        
        String fsrPrefixKey = "fsr[";
        String fsrKeys = "";

        for (byte index = 0; index < Fsr_Count; index++) {
            fsrKeys = fsrKeys + fsrPrefixKey + String(index) + String("]");
            if (index < Fsr_Count - 1) {
                fsrKeys = fsrKeys + String(",");
            }
        }
        result = result + fsrKeys;        
        recordHeader = StrToCharArr(result);
    }
    return recordHeader;
}

MemorySanityHandler * FileConfigHandler::getMemorySanityHandler() {
    if (!currentMemorySanityHandler) {
        free(currentMemorySanityHandler);
    }
    currentMemorySanityHandler = new MemorySanityHandler();
    currentMemorySanityHandler->setup(getRecordFileName());
    return currentMemorySanityHandler;
}

void FileConfigHandler::updateRecordFileNameIfNeeded() {
    if (currentMemorySanityHandler != NULL 
            && currentMemorySanityHandler->getState() == ENDED 
            && currentMemorySanityHandler->isRecordValidForWrite) {
        updateRecordCount((recordCount+1)%MAX_RECORDS);
        free(recordFileName); // dealloc previous name
        recordFileName = NULL;  // 
    }
}

void FileConfigHandler::loop() {
    updateRecordFileNameIfNeeded();
}

char * FileConfigHandler::currentRecordName() {
    String prefix = "rec_";
    String postfix = ".bin";
    if (currentRecordFileName == NULL) {
    // May switch with call to 'getRecordFile()'
        String result = "";
        String recordCountStr = String(sd_recordCount, DEC);
        result = prefix + recordCountStr + postfix;
        currentRecordFileName = StrToCharArr(result);
    }

    return currentRecordFileName;
}

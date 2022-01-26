#ifndef TIMEHANDLER_H
#define TIMEHANDLER_H
#include <TimeLib.h>

#include "../Toolbox/Utils.h"

/*  code to process time sync messages from the serial port   */
#define TIME_HEADER  "T"   // Header tag for serial time sync message


class TimeHandler {

private:
    IntervalTimer intervalTimer;
    unsigned long processSyncMessage();
    
public:
    TimeHandler();
    void setup();
    void loop();
};

#endif
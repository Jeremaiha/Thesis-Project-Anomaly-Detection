#ifndef TIMEHANDLER_H
#define TIMEHANDLER_H
#include <TimeLib.h>
#include "../Toolbox/Utils.h"

#define TIME_HEADER  "T"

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

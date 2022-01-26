#include "TimeHandler.h"

// Private


unsigned long TimeHandler::processSyncMessage() {
    unsigned long pctime = 0L;
    const unsigned long DEFAULT_TIME = 1357041600; // Jan 1 2013 

    if(Serial.find(TIME_HEADER)) {
        pctime = Serial.parseInt();
        return pctime;
        if( pctime < DEFAULT_TIME) { // check the value is a valid time (greater than Jan 1 2013)
        pctime = 0L; // return 0 to indicate that the time is not valid
        }
    }
    return pctime;
}


// Public

TimeHandler::TimeHandler() { }

void TimeHandler::setup(){
    setSyncProvider(getTeensy3Time);

    if (timeStatus()!= timeSet) {
        Serial.println("Unable to sync with the RTC");
    } else {
        Serial.println("RTC has set the system time");
    }

}

void TimeHandler::loop(){
    if (Serial.available()) {
        time_t t = processSyncMessage();
        if (t != 0) {
            Teensy3Clock.set(t); // set the RTC
            setTime(t);
        }
    }    
}

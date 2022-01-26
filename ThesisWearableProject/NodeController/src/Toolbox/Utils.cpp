#include "Utils.h"

// Data Objects


// Functionality

char * StrToCharArr(String input)
{
    unsigned int inputLength = input.length() + 1;
    char * buffer = new char[inputLength];
    input.toCharArray(buffer, inputLength);

    return buffer;
}

time_t getTeensy3Time() {
    return Teensy3Clock.get();
}

//#include <ADC.h>
//#include <ADC_util.h>
#include <TimeLib.h>
#include "BufferedSerial.h"
#include "ByteBuffer.h"

const uint16_t BUFFER_SIZE = 256;
BufferedSerial serial = BufferedSerial(BUFFER_SIZE , BUFFER_SIZE);
ByteBuffer send_buffer;

const int USB_MaxBufferSize = 18;
int currentBufferIndex = 1;

IntervalTimer IT_onboardLed;
IntervalTimer IT_readSensors;
IntervalTimer IT_writeUSB;

#define PINS 2

byte ledState = LOW;
uint8_t adc_pins_fsr[] = { A0, A1, A2, A3, A4, A5 };
int value = 0;
int pin = 0;
DataFrame globalDF;

unsigned long lastNow = 0;

byte getTimestamp() {
    unsigned long currentNow = now();

    if (currentNow > lastNow) {
      lastNow = currentNow;
    }
    return currentNow%255;
}

void blinkLed() {
    ledState = (ledState == LOW) ? HIGH : LOW;
    digitalWriteFast(LED_BUILTIN, ledState);
}

typedef struct {
    byte timestamp;
    const byte FSR_COUNT = sizeof(adc_pins_fsrs) / sizeof(*adc_pins_fsrs);
    int piezo;
    int fsrs[FSR_COUNT];

    void sampleSensors() {
//        timestamp = getTimestamp();
        
        for (int index = 0; index < FSR_COUNT; index++) {
            fsrs[index] = analogRead(adc_pins_fsrs[index]);
        }
    }
    
}DataFrame;

void staticReadSensorsInterrupt() {

    noInterrupts();
    
    DataFrame data;
    data.sampleSensors();
    send_buffer.putInt(data.piezo);
    for (int index = 0; index < FSR_COUNT; index++) {        
        send_buffer.putInt(data.fsrs[index]);
    }
    
    interrupts();
}

void staticWriteUSB() {
    
    if (!serial.isBusySending()) {
        serial.sendSerialPacket(&send_buffer);
    }
}

void setup()
{
    pinMode(LED_BUILTIN, OUTPUT);

    pinMode(adc_pins_piezo, INPUT);
    for (int i = 0; i < PINS; i++) {
        pinMode(adc_pins_fsrs[i], INPUT);
    }
    serial.init(0, 115200);
    send_buffer.init(BUFFER_SIZE);
  

    IT_onboardLed.begin(blinkLed, 500000); // Every half second

    IT_readSensors.begin(staticReadSensorsInterrupt, 100);
    IT_writeUSB.begin(staticWriteUSB, 2000);
    
    send_buffer.clear();
}


void loop()
{
    serial.update();
}

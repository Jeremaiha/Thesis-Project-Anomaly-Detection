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

byte ledState = LOW;


ADC *adc = new ADC(); // adc object

//#if defined(ADC_TEENSY_3_6) // Teensy 3.6
#define PINS 2
uint8_t adc_pins_fsr[] = { A0, A1 };
uint8_t adc_pins_piezo[] = { A9 };

//#endif // defined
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
        piezo = adc->analogRead(adc_pins_piezos[0]);
        for (int index = 0; index < FSR_COUNT; index++) {
            fsrs[index] = adc->analogRead(adc_pins_fsrs[index]);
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
    
    ///// ADC0 ////
    adc->adc0->setAveraging(16);                                    // set number of averages
    adc->adc0->setResolution(12);                                   // set bits of resolution
    adc->adc0->setConversionSpeed(ADC_CONVERSION_SPEED::VERY_HIGH_SPEED); // change the conversion speed
    adc->adc0->setSamplingSpeed(ADC_SAMPLING_SPEED::VERY_HIGH_SPEED);     // change the sampling speed

////// ADC1 /////
#ifdef ADC_DUAL_ADCS
    adc->adc1->setAveraging(16);                                    // set number of averages
    adc->adc1->setResolution(12);                                   // set bits of resolution
    adc->adc1->setConversionSpeed(ADC_CONVERSION_SPEED::VERY_HIGH_SPEED); // change the conversion speed
    adc->adc1->setSamplingSpeed(ADC_SAMPLING_SPEED::VERY_HIGH_SPEED);     // change the sampling speed
#endif

    IT_onboardLed.begin(blinkLed, 500000); // Every half second

    IT_readSensors.begin(staticReadSensorsInterrupt, 100);
    IT_writeUSB.begin(staticWriteUSB, 2000);
    
    send_buffer.clear();
}

int value = 0;
int pin = 0;
DataFrame globalDF;
void loop()
{
    serial.update();

    // Print errors, if any.
    if (adc->adc0->fail_flag != ADC_ERROR::CLEAR)
    {
        Serial.print("ADC0: ");
        Serial.println(getStringADCError(adc->adc0->fail_flag));
    }
#ifdef ADC_DUAL_ADCS
    if (adc->adc1->fail_flag != ADC_ERROR::CLEAR)
    {
        Serial.print("ADC1: ");
        Serial.println(getStringADCError(adc->adc1->fail_flag));
    }
#endif
    adc->resetError();

 
}

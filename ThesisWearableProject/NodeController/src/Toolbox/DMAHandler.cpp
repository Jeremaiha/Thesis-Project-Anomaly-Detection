#include "DMAHandler.h"

// Teensy 4.1
#define PINS 1
#define DIG_PINS 10
#define PINS_DIFF 0

const byte NumAdcSamples = 8;

ADC *adc; // adc object

static const uint8_t adc_pins_acc[] = { A14, A12, A13 };
static const uint8_t adc_pins_piezos[] = { A15 };
static const uint8_t adc_pins_fsrs[] = { A9, A8, A7, A6, A3, A2, A18, A17 };


// DMA - Instance Methods

DMAHandler::DMAHandler() { 
    
}

DMAHandler::~DMAHandler() { 
    // Free all non-null values.
}

void DMAHandler::setup() {
    
    // Pins Setup
    const byte ADC_MAX_FSR = sizeof(adc_pins_fsrs) / sizeof(*adc_pins_fsrs); // 12
    for (byte i = 0; i < ADC_MAX_FSR; i++) {
        pinMode(adc_pins_fsrs[i], INPUT);
    }
    for (byte i = 0; i < 3; i++) {
        pinMode(adc_pins_acc[i], INPUT);
    }
    pinMode(adc_pins_piezos[0], INPUT);

    // Channel setup
    adc = new ADC();
   
    // ADC setup
    uint8_t resolutionBits = 12;
    adc->adc0->setResolution(resolutionBits); // set bits of resolution
    adc->adc0->setConversionSpeed(ADC_CONVERSION_SPEED::VERY_HIGH_SPEED);
    adc->adc0->setSamplingSpeed(ADC_SAMPLING_SPEED::VERY_HIGH_SPEED);
    adc->adc0->setReference(ADC_REFERENCE::REF_3V3);
    adc->adc1->setAveraging(32);

    adc->adc1->setResolution(resolutionBits); // set bits of resolution
    adc->adc1->setConversionSpeed(ADC_CONVERSION_SPEED::VERY_HIGH_SPEED);
    adc->adc1->setSamplingSpeed(ADC_SAMPLING_SPEED::VERY_HIGH_SPEED);
    adc->adc1->setReference(ADC_REFERENCE::REF_3V3);
    adc->adc1->setAveraging(32);

}

volatile void DMAHandler::saveAdcBufferToStorage(SensorsData &storage) {
    float voltage = 3.3;
    uint32_t MaxValue = adc->adc0->getMaxValue();

    storage.piezo            = adc->analogRead(adc_pins_piezos[0] * voltage / MaxValue) ; // Piezo
    storage.accelerometer[0] = adc->analogRead(adc_pins_acc[0] * voltage / MaxValue); // X
    storage.accelerometer[1] = adc->analogRead(adc_pins_acc[1] * voltage / MaxValue); // Y
    storage.accelerometer[2] = adc->analogRead(adc_pins_acc[2] * voltage / MaxValue); // Z

    const byte ADC_MAX_FSR = 6; // 6
    const byte StructIndent = 2; // 2
    for (byte fsrIndex = 0; fsrIndex < ADC_MAX_FSR; fsrIndex++) {
        storage.fsrs[fsrIndex] = adc->analogRead(adc_pins_fsrs[fsrIndex] * voltage / MaxValue);
        storage.fsrs[fsrIndex+ADC_MAX_FSR + StructIndent] = adc->analogRead(adc_pins_fsrs[fsrIndex+ADC_MAX_FSR + StructIndent] * voltage / MaxValue);
    }
}

volatile void DMAHandler::sampleToStorage(SensorsData &storage) {
    // Convert to voltage => value * 3.3 / adc->adc0->getMaxValue()
    float voltage = 3.3;
    uint32_t MaxValue = adc->adc0->getMaxValue();

    storage.piezo            = (uint16_t) (adc->analogRead(adc_pins_piezos[0])) ; // Piezo
    // storage.accelerometer[0] = adc->analogRead(adc_pins_acc[0] * voltage / MaxValue); // X
    // storage.accelerometer[1] = adc->analogRead(adc_pins_acc[1] * voltage / MaxValue); // Y
    // storage.accelerometer[2] = adc->analogRead(adc_pins_acc[2] * voltage / MaxValue); // Z

    // const byte ADC_MAX_FSR = sizeof(adc_pins_fsrs) / sizeof(*adc_pins_fsrs); // 12
    const byte ADC_MAX_FSR = 8;
    for (byte fsrIndex = 0; fsrIndex < ADC_MAX_FSR; fsrIndex++) {
        storage.fsrs[fsrIndex] = (uint16_t) (adc->analogRead(adc_pins_fsrs[fsrIndex]));
    }
}


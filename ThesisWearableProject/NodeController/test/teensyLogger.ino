#include <SD.h>
#include <SPI.h>

const int chipSelect = BUILTIN_SDCARD;

void setup()
{
    // Open serial communications and wait for port to open:
    Serial.begin(9600);
    while (!Serial)
    {
        ;
    }

    Serial.print("Initializing SD card...");

    // see if the card is present and can be initialized:
    if (!SD.begin(chipSelect))
    {
        Serial.println("Card failed, or not present");
        // don't do anything more:
        return;
    }
    Serial.println("card initialized.");
}

void loop()
{
    // make a string for assembling the data to log:
    String dataString = "";

    // read three sensors and append to the string:
    for (int analogPin = 0; analogPin < 3; analogPin++)
    {
        int sensor = analogRead(analogPin);
        dataString += String(sensor);
        if (analogPin < 2)
        {
            dataString += ",";
        }
    }

    // open the file.
    File dataFile = SD.open("datalog.txt", FILE_WRITE);

    // if the file is available, write to it:
    if (dataFile)
    {
        dataFile.println(dataString);
        dataFile.close();
        // print to the serial port too:
        Serial.println(dataString);
    }
    else
    {
        Serial.println("error opening datalog.txt");
    }
}

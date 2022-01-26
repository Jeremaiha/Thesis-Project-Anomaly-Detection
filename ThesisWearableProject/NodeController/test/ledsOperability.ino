
const int ledPinNoWound = 3;
const int ledPinFleshWound = 5;
const int ledPinPenetrationWound = 9;

void turnAllOff() {
    digitalWrite(ledPinNoWound, LOW);
    digitalWrite(ledPinFleshWound, LOW);
    digitalWrite(ledPinPenetrationWound, LOW);
}

void setup()
{
    Serial.begin(115200);
    while (!Serial);
}

void loop() {
    digitalWrite(ledPinNoWound, HIGH);
    delay(1000);
    digitalWrite(ledPinFleshWound, HIGH);
    delay(1000);
    digitalWrite(ledPinPenetrationWound, HIGH);
    delay(1000);

    turnAllOff();
}
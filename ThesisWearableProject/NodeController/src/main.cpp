#include "ContextHandler.h"

DMAHandler* DMAHandler::instance;
CacheHandler* CacheHandler::instance;
ContextHandler contextHandler;


void setup()
{
    contextHandler.setup();
}

void loop()
{
    contextHandler.loop();
}

/*
Arduino Buffered Serial
A library that helps establish buffered serial communication with a 
host application.
Copyright (C) 2010 Sigurður Örn Aðalgeirsson (siggi@media.mit.edu)

This library is free software; you can redistribute it and/or
modify it under the terms of the GNU Lesser General Public
License as published by the Free Software Foundation; either
version 2.1 of the License, or (at your option) any later version.

This library is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU
Lesser General Public License for more details.

You should have received a copy of the GNU Lesser General Public
License along with this library; if not, write to the Free Software
Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA  02110-1301  USA
*/


#include "BufferedSerial.h"
#include "ByteBuffer.h"


BufferedSerial::BufferedSerial(uint16_t in_buf_size, uint16_t out_buf_size){
	serial_in_checksum = 0;

	incoming_buffer = (ByteBuffer*)malloc(sizeof(ByteBuffer));
	outgoing_buffer = (ByteBuffer*)malloc(sizeof(ByteBuffer));
	temp_buffer = (ByteBuffer*)malloc(sizeof(ByteBuffer));

	incoming_buffer->init(in_buf_size);
	outgoing_buffer->init(out_buf_size);
	temp_buffer->init(10);

	byte1 = 0;
	byte2 = 0;
	byte3 = 0;
	byte4 = 0;

	handlePacketFunction = 0;
}

void BufferedSerial::init(int serial_port, long baud_rate){
	_serial_port = serial_port;

	if( serial_port == 0)
		Serial.begin(baud_rate);

}



bool BufferedSerial::isBusySending(){
	return ( outgoing_buffer->getSize() > 0 );
}

// Sends a single byte
int BufferedSerial::sendSerialByte(byte b){
	return outgoing_buffer->put(b);
}

// Sends a packet with a header and a checksum
int BufferedSerial::sendSerialPacket(ByteBuffer* packet_buffer){
	// Copy buffer and calc checksum
	byte checksum = 0;
    bool doOnce = true;
    if (doOnce) {
        outgoing_buffer->put( '<' );
        doOnce = false;
    }
	while( packet_buffer->getSize() > 0 ){
		byte b = packet_buffer->get();
		outgoing_buffer->put(b);
		checksum += b;
	}

	// outgoing_buffer->put( checksum );
    outgoing_buffer->put( '>' );
    packet_buffer->clear();

	return 0;
}

// Sends a raw packet with no header or checksum
int BufferedSerial::sendRawSerial(ByteBuffer* packet_buffer){
	while( packet_buffer->getSize() > 0 ){
		byte b = packet_buffer->get();
		outgoing_buffer->put(b);
	}

	return 0;
}

int BufferedSerial::sendBatch(ByteBuffer* packet_buffer){
    if (packet_buffer->spaceLeftInBuffer()-2 == 0) {
        outgoing_buffer->putInFront('<');

        while(packet_buffer->getSize() > 0) {
            byte b = packet_buffer->get();
            outgoing_buffer->put(b);
        }
        outgoing_buffer->put('>');
        return 1;
    } else if (packet_buffer->spaceLeftInBuffer() == 0) {
        return 1;
    }    

    return 0;
}

bool BufferedSerial::trySend() {
    // If we should be sending stuff
	if( outgoing_buffer->getSize() > 0 ){
		// If serial port not currently busy
		if( _serial_port == 0 ) {
            Serial.write(outgoing_buffer->getData(), outgoing_buffer->getCapacity());
            return true;
        }
			// Serial.write( outgoing_buffer->get() );
	}
    return false;
}

void BufferedSerial::update(){

	// If we have received stuff
	if( _serial_port == 0 ){
		while( Serial.available() != 0 ) {
			byte incoming = Serial.read();
			handleIncomingByte(incoming);
		}
	}

#if defined(__AVR_ATmega1280__)
	else if( _serial_port == 1 ){
		while( Serial1.available() != 0 ) {
			byte incoming = Serial1.read();
			handleIncomingByte(incoming);
		}
	}
	else if( _serial_port == 2 ){
		while( Serial2.available() != 0 ) {
			byte incoming = Serial2.read();
			handleIncomingByte(incoming);
		}
	}
	else if( _serial_port == 3 ){
		while( Serial3.available() != 0 ) {
			byte incoming = Serial3.read();
			handleIncomingByte(incoming);
		}
	}
#endif

	// If we should be sending stuff
	if( outgoing_buffer->getSize() > 0 ){
		// If serial port not currently busy
		if( _serial_port == 0 )
			Serial.write( outgoing_buffer->get() );
	}
}

void BufferedSerial::setPacketHandler(void (*packetHandlerFunction)(ByteBuffer*)){
	handlePacketFunction = packetHandlerFunction;
}


void BufferedSerial::handleIncomingByte(byte incoming){

	// If buffer overflows then reset (we could do something smarter here)
	if( (size_t)incoming_buffer->getSize() == incoming_buffer->getCapacity() ){
		incoming_buffer->clear();
	}

	incoming_buffer->put( incoming );
	serial_in_checksum += incoming;

	byte1 = byte2;
	byte2 = byte3;
	byte3 = byte4;
	byte4 = incoming;

	// If we have a full packet ready
	if( byte1==1 && byte2==2 && byte3==3 && byte4==4  ){
		// Remove header from buffer
		incoming_buffer->getFromBack();
		incoming_buffer->getFromBack();
		incoming_buffer->getFromBack();
		incoming_buffer->getFromBack();
		
		byte checksum_received = incoming_buffer->getFromBack();

		// Remove the whole header from the calculated checksum
		serial_in_checksum -= checksum_received + 10;

		// If checksums don't match, then do something ()
		if( checksum_received != serial_in_checksum ){
			;	// We could do something about this here
		}

		// We have a successful packet
		else{
		
			if( handlePacketFunction != 0 )
				handlePacketFunction(incoming_buffer);
			else
				handlePacketDefault(incoming_buffer);
		}

		// Clear variables
		incoming_buffer->clear();
		serial_in_checksum = 0;
	}

}

void BufferedSerial::handlePacketDefault(ByteBuffer* packet){
	// We could do something here like send the data to the host again for debug
	// Or just do nothing
	return;
}

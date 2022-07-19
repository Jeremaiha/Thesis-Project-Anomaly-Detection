import pandas as pd
import serial
import platform
from ..ManagerProtocol import ManagerProtocol
from datetime import datetime

class Microcontroller(ManagerProtocol):

    # Life-cycle

    def __init__(self):
        print('Setup..')
        self._Cache_Limit = 2000
        self._cache = pd.DataFrame([], columns=['piezo', 'fsr-1', 'fsr-2', 'fsr-3', 'fsr-4', 'fsr-5', 'fsr-6', 'fsr-7', 'fsr-8'])
        self._frame = self._cache.copy()
        self._cache_list = []


    def _start(self):
        self._targetController = self.find_teensy(baud_rate=2000000, timeout = 3)
        print('Did set target controller - ')
        print(self._targetController)
    
    def _run(self):
        print('run')
        result = self.unfold_packet()
        # print('ulfolded: ' + str(result))
        result = self.convert_packet_to_data(result)
        # print('convert packet to data: ' + str(result))
        # self.convert_data_frame(result)
        # print('convert data frame: ' + str(self._cache_list))
        self.__save_data_to_frame(result)
        
    def _restart(self):
        print('restart')

    def requestFrame(self):        
        result = self.__flush_data()
        return result
        # return self._frame
        # return ['self._frame', 'test', 'frame']

    # Features

    def __flush_data(self):
        current_frame = pd.DataFrame(self._cache_list, columns=['piezo', 'fsr-1', 'fsr-2', 'fsr-3', 'fsr-4', 'fsr-5', 'fsr-6', 'fsr-7', 'fsr-8', 'Timestamp'])
        self._cache_list = []
        return current_frame

    def __save_data_to_frame(self, data):
        data_len = len(data)
        if data_len == 0:
            return
        # Append new data
        self._cache_list.extend(data)


    def unfold_packet(self):
        startMarker = 60
        endMarker = 62
        result = bytearray()
        x = "z"
        byteCount = -1
        print('try')        
        while ord(x) != startMarker:
            x = self._targetController.read()
            print(x)
        
        while ord(x) != endMarker:
            if ord(x) != startMarker:
                result.append(ord(x))
                byteCount += 1
            x = self._targetController.read()

        return result

    def convert_packet_to_data(self, packet):
        result = []
        packet_len = len(packet)
        fsrs = []
        if packet_len >= 4:
            for index in range(0, packet_len-18, 18):
                
                piezo = self.intFromBytes(bytearray([packet[index], packet[index+1]]))
                fsrs.append(self.intFromBytes(bytearray([packet[index+2], packet[index+3]])))
                fsrs.append(self.intFromBytes(bytearray([packet[index+4], packet[index+5]])))
                fsrs.append(self.intFromBytes(bytearray([packet[index+6], packet[index+7]])))
                fsrs.append(self.intFromBytes(bytearray([packet[index+8], packet[index+9]])))
                fsrs.append(self.intFromBytes(bytearray([packet[index+10], packet[index+11]])))
                fsrs.append(self.intFromBytes(bytearray([packet[index+12], packet[index+13]])))
                fsrs.append(self.intFromBytes(bytearray([packet[index+14], packet[index+15]])))
                fsrs.append(self.intFromBytes(bytearray([packet[index+16], packet[index+17]])))

                # result.append([piezo, fsrs[0], fsrs[1], fsrs[2], datetime.timestamp(datetime.now())])
                result.append([piezo, fsrs[0], fsrs[1], fsrs[2], fsrs[3], fsrs[4], fsrs[5], fsrs[6], fsrs[7], datetime.timestamp(datetime.now())])
                # result.append([piezo, fsrs[0], fsrs[1], datetime.timestamp(datetime.now())])

        return result

    def convert_data_frame(self, data):
        data_len = len(data)
        if data_len == 0:
            return
        # Not in limit, still recording
        if self._Cache_Limit > len(self._cache_list):
            self._cache_list.extend(data)
        else: # Once got to limit,
            self._cache = self._frame.copy()
            self._frame = pd.DataFrame(self._cache_list, columns=['piezo', 'fsr-1', 'fsr-2', 'fsr-3', 'fsr-4', 'fsr-5', 'fsr-6', 'fsr-7', 'fsr-8', 'Timestamp'])
            self._frame.to_csv('./frame.csv', index=False)
            self._cache_list = data
        
        self._cache = pd.DataFrame(self._cache_list, columns=['piezo', 'fsr-1', 'fsr-2', 'fsr-3', 'fsr-4', 'fsr-5', 'fsr-6', 'fsr-7', 'fsr-8', 'Timestamp'])
        self._cache = self._cache.astype('float')

    def getPortPrefixByPlatform(self):
        return 'ttyACM' if platform.system() == 'Linux' else 'cu.usbmodem801'
        # return 'ttyACM' if IS_SoM else 'cu.usbmodem'

    def find_teensy(self, serial_number = None, baud_rate=9600, timeout=3):
        ports = list(serial.tools.list_ports.comports())
        if serial_number == None:
            for port in ports:
                if str.__contains__(str(port.device), self.getPortPrefixByPlatform()):
                    return serial.Serial(port=port.device, baudrate=baud_rate)
            raise IOError("Could not find any USB - is it plugged in?")

        for port in ports:
            if str.__contains__(str(port.device), serial_number):
                return serial.Serial(port=port.device, baudrate=baud_rate)
        raise IOError("Could not find an Teensy 4.1 - is it plugged in?")

    def intFromBytes(self, bytes_arr):
        # Packet_int_Endian_type = 'little' if b'\x00' in bytes_arr else 'big'

        # Converting to int
        int_val_bigE = int.from_bytes(bytes_arr, 'big')
        int_val_littleE = int.from_bytes(bytes_arr, 'little')
        return min(int_val_bigE, int_val_littleE)


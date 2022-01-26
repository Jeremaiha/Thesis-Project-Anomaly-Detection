import pandas as pd
import serial
import platform
from ..ManagerProtocol import ManagerProtocol

class Microcontroller(ManagerProtocol):

    # Life-cycle

    def __init__(self):
        print('Setup..')
        self._Cache_Limit = 4096
        self.frame = pd.DataFrame([], columns=['piezo', 'fsr-0', 'fsr-1', 'Timestamp'])

    def _start(self):
        self._targetController = self.find_teensy(baud_rate=115200, timeout = 3)
        print('Did set target controller - ')
        print(self._targetController)
    
    def _run(self):
        print('run')

    def _restart(self):
        print('restart')


    # Features

    def unfold_packet(self):
        global startMarker, endMarker
        result = bytearray()
        x = "z"
        byteCount = -1

        while ord(x) != startMarker:
            x = targetController.read()
        
        while ord(x) != endMarker:
            if ord(x) != startMarker:
                result.append(ord(x))
                byteCount += 1
            x = targetController.read()

        return result

    def convert_packet_to_data(self):
        result = []
        packet_len = len(packet)
        fsrs = []
        if packet_len >= 4:
            for index in range(0, packet_len-9, 9):
                
                piezo = intFromBytes(bytearray([packet[index], packet[index+1]]))
                fsrs.append(intFromBytes(bytearray([packet[index+2], packet[index+3]])))
                fsrs.append(intFromBytes(bytearray([packet[index+4], packet[index+5]])))
                fsrs.append(intFromBytes(bytearray([packet[index+6], packet[index+7]])))
                fsrs.append(intFromBytes(bytearray([packet[index+8], packet[index+9]])))

                result.append([piezo, fsrs[0], fsr[1], fsr[2], datetime.timestamp(datetime.now())])

        return result

    def convert_data_frame(self, data):
        data_len = len(data)
        if data_len == 0:
            return
        # Not in limit, still recording
        if self._Cache_Limit > len(self._cache_list):
            self._cache_list.extend(data)
        else: # Once got to limit,
            self.cache = self.frame.copy()
            self.frame = pd.DataFrame(self._cache_list, columns=['piezo', 'fsr-0', 'fsr-1', 'Timestamp'])
            
            self._cache_list = data
        
        self._cache = pd.DataFrame(self._cache_list, columns=['piezo', 'fsr-0', 'fsr-1', 'Timestamp'])
        self._cache = self._cache.astype('float')

    def getPortPrefixByPlatform(self):
        return 'ttyACM' if platform.system() == 'Linux' else 'cu.usbmodem'
        # return 'ttyACM' if IS_SoM else 'cu.usbmodem'

    def find_teensy(self, serial_number = None, baud_rate=9600, timeout=3):
        ports = list(serial.tools.list_ports.comports())
        
        if serial_number == None:
            for port in ports:
                if str.__contains__(str(port.device), self.getPortPrefixByPlatform()):
                    return serial.Serial(port.device)
            raise IOError("Could not find any USB - is it plugged in?")

        for port in ports:
            if str.__contains__(str(port.device), serial_number):
                return serial.Serial(port.device)
        raise IOError("Could not find an Teensy 4.1 - is it plugged in?")

    def intFromBytes(self, bytes_arr):
        # Packet_int_Endian_type = 'little' if b'\x00' in bytes_arr else 'big'

        # Converting to int
        int_val_bigE = int.from_bytes(bytes_arr, 'big')
        int_val_littleE = int.from_bytes(bytes_arr, 'little')
        return min(int_val_bigE, int_val_littleE)


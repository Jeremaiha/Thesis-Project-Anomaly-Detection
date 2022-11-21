from __future__ import print_function

import enum
import re
import struct
import sys
import threading
import time
import pandas as pd
import numpy as np

import serial
from serial.tools.list_ports import comports
import matplotlib.pyplot as plt
from datetime import datetime

# from common import *


def pack(fmt, *args):
    return struct.pack('<' + fmt, *args)

def unpack(fmt, *args):
    return struct.unpack('<' + fmt, *args)

def text(scr, font, txt, pos, clr=(255,255,255)):
    scr.blit(font.render(txt, True, clr), pos)


def multichr(ords):
    if sys.version_info[0] >= 3:
        return bytes(ords)
    else:
        return ''.join(map(chr, ords))

def multiord(b):
    if sys.version_info[0] >= 3:
        return list(b)
    else:
        return map(ord, b)

class Arm(enum.Enum):
    UNKNOWN = 0
    RIGHT = 1
    LEFT = 2

class XDirection(enum.Enum):
    UNKNOWN = 0
    X_TOWARD_WRIST = 1
    X_TOWARD_ELBOW = 2

class Pose(enum.Enum):
    REST = 0
    FIST = 1
    WAVE_IN = 2
    WAVE_OUT = 3
    FINGERS_SPREAD = 4
    THUMB_TO_PINKY = 5
    UNKNOWN = 255


class Packet(object):
    def __init__(self, ords):
        self.typ = ords[0]
        self.cls = ords[2]
        self.cmd = ords[3]
        self.payload = multichr(ords[4:])

    def __repr__(self):
        return 'Packet(%02X, %02X, %02X, [%s])' % \
            (self.typ, self.cls, self.cmd,
             ' '.join('%02X' % b for b in multiord(self.payload)))


class BT(object):
    '''Implements the non-Myo-specific details of the Bluetooth protocol.'''
    def __init__(self, tty):
        self.ser = serial.Serial(port=tty, baudrate=9600, dsrdtr=1)
        self.buf = []
        self.lock = threading.Lock()
        self.handlers = []

    ## internal data-handling methods
    def recv_packet(self, timeout=None):
        t0 = time.time()
        self.ser.timeout = None
        while timeout is None or time.time() < t0 + timeout:
            if timeout is not None: self.ser.timeout = t0 + timeout - time.time()
            c = self.ser.read()
            if not c: return None

            ret = self.proc_byte(ord(c))
            if ret:
                if ret.typ == 0x80:
                    self.handle_event(ret)
                return ret

    def recv_packets(self, timeout=.5):
        res = []
        t0 = time.time()
        while time.time() < t0 + timeout:
            p = self.recv_packet(t0 + timeout - time.time())
            if not p: return res
            res.append(p)
        return res

    def proc_byte(self, c):
        if not self.buf:
            if c in [0x00, 0x80, 0x08, 0x88]:
                self.buf.append(c)
            return None
        elif len(self.buf) == 1:
            self.buf.append(c)
            self.packet_len = 4 + (self.buf[0] & 0x07) + self.buf[1]
            return None
        else:
            self.buf.append(c)

        if self.packet_len and len(self.buf) == self.packet_len:
            p = Packet(self.buf)
            self.buf = []
            return p
        return None

    def handle_event(self, p):
        for h in self.handlers:
            h(p)

    def add_handler(self, h):
        self.handlers.append(h)

    def remove_handler(self, h):
        try: self.handlers.remove(h)
        except ValueError: pass

    def wait_event(self, cls, cmd):
        res = [None]
        def h(p):
            if p.cls == cls and p.cmd == cmd:
                res[0] = p
        self.add_handler(h)
        while res[0] is None:
            self.recv_packet()
        self.remove_handler(h)
        return res[0]

    ## specific BLE commands
    def connect(self, addr):
        return self.send_command(6, 3, pack('6sBHHHH', multichr(addr), 0, 6, 6, 64, 0))

    def get_connections(self):
        return self.send_command(0, 6)

    def discover(self):
        return self.send_command(6, 2, b'\x01')

    def end_scan(self):
        return self.send_command(6, 4)

    def disconnect(self, h):
        return self.send_command(3, 0, pack('B', h))

    def read_attr(self, con, attr):
        self.send_command(4, 4, pack('BH', con, attr))
        return self.wait_event(4, 5)

    def write_attr(self, con, attr, val):
        self.send_command(4, 5, pack('BHB', con, attr, len(val)) + val)
        return self.wait_event(4, 1)

    def send_command(self, cls, cmd, payload=b'', wait_resp=True):
        s = pack('4B', 0, len(payload), cls, cmd) + payload
        self.ser.write(s)

        while True:
            p = self.recv_packet()

            ## no timeout, so p won't be None
            if p.typ == 0: return p

            ## not a response: must be an event
            self.handle_event(p)


class MyoRaw(object):
    '''Implements the Myo-specific communication protocol.'''

    def __init__(self, tty=None):
        if tty is None:
            tty = self.detect_tty()
        if tty is None:
            raise ValueError('Myo dongle not found!')

        self.bt = BT(tty)
        self.conn = None
        self.emg_handlers = []
        self.imu_handlers = []
        self.arm_handlers = []
        self.pose_handlers = []

        self._Frame_Limit = 20
        # self._data_emg = pd.DataFrame({'emg-1':[],'emg-2':[],'emg-3':[],'emg-4':[],'emg-5':[],'emg-6':[],'emg-7':[],'emg-8':[]})
        # self._data_motion = pd.DataFrame({'qut-1':[],'quat-i':[],'quat-j':[],'quat-k':[],'gyr-x':[],'gyr-y':[],'gyr-z':[], 'acc-x':[], 'acc-y':[],'acc-z':[]})
        self._data_emg = []
        self._data_motion = []
        
        # self._temp = pd.DataFrame([], columns=['emg-1', 'emg-2', 'emg-3', 'emg-4', 'emg-5', 'emg-6', 'emg-7', 'emg-8'])

        # self._init_frames()
        

    def _init_frames(self):
        self._cache_emg = self._data_emg.copy()
        self._cache_emg.columns = self._data_emg.columns
        # if self._data_emg is not None:
        
        # if self._data_motion is not None:
        self._cache_motion = self._data_motion.copy()
        self._cache_motion.columns = self._data_motion.columns

        self._data_emg = pd.DataFrame({'emg-1':[],'emg-2':[],'emg-3':[],'emg-4':[],'emg-5':[],'emg-6':[],'emg-7':[],'emg-8':[], 'Timestamp':0})
        self._data_motion = pd.DataFrame({'qut-1':[],'quat-i':[],'quat-j':[],'quat-k':[],'gyr-x':[],'gyr-y':[],'gyr-z':[], 'acc-x':[], 'acc-y':[],'acc-z':[], 'Timestamp':0})

    def getMyoData(self):
        if ( self._cache_emg.shape[0] > self._Frame_Limit and self._cache_motion.shape[0] > self._Frame_Limit):
            # obj = (self._cache_emg.copy(), self._cache_motion.copy())
            df1 = self._cache_emg.copy()
            df2 = self._cache_motion.copy()
            df1.columns = self._cache_emg.columns
            df2.columns = self._cache_motion.columns
            self._cache_emg = pd.DataFrame({'emg-1':[],'emg-2':[],'emg-3':[],'emg-4':[],'emg-5':[],'emg-6':[],'emg-7':[],'emg-8':[]})            
            self._cache_motion = pd.DataFrame({'qut-1':[],'quat-i':[],'quat-j':[],'quat-k':[],'gyr-x':[],'gyr-y':[],'gyr-z':[], 'acc-x':[], 'acc-y':[],'acc-z':[]})
            return [df1, df2]

        return None

    def detect_tty(self):
        for p in comports():
            if re.search(r'PID=2458:0*1', p[2]):
                print('using device:', p[0])
                return p[0]

        return None

    def run(self, timeout=None):
        # self.bt.recv_packet(timeout)
        if tty is None:
            return False

        dataFrame = self.bt.recv_packet(timeout)
        return True
        # print('dataframe:')
        # self._data_emg.columns = ['emg-1', 'emg-2', 'emg-3', 'emg-4', 'emg-5', 'emg-6', 'emg-7', 'emg-8']
        # self._data_motion.columns = ['qut-1','quat-i','quat-j','quat-k','gyr-x','gyr-y','gyr-z', 'acc-x', 'acc-y','acc-z']
        # if len(self._data_emg) > 2:
        #     print(self._data_motion.head())
            
        #  Save dataframe to csv, and run offline.
        # print(self._data_emg)

    def requestFrame(self):
        data_emg = self._data_emg.copy()
        data_motion = self._data_motion.copy()
        df_emg = pd.DataFrame(data_emg, columns=['emg-1', 'emg-2', 'emg-3', 'emg-4', 'emg-5', 'emg-6', 'emg-7', 'emg-8', 'Timestamp'])
        df_motion = pd.DataFrame(data_motion, columns=['qut-1','quat-i','quat-j','quat-k','gyr-x','gyr-y','gyr-z', 'acc-x', 'acc-y','acc-z', 'Timestamp'])
        self._data_emg = []
        self._data_motion = []
        return [df_emg, df_motion]
        # if len(self._data_emg) > 5 and len(self._data_motion) > 5:
        # return []

    def connect(self):
        ## stop everything from before
        self.bt.end_scan()
        self.bt.disconnect(0)
        self.bt.disconnect(1)
        self.bt.disconnect(2)

        ## start scanning
        print('scanning...')
        self.bt.discover()
        while True:
            p = self.bt.recv_packet()
            # print('scan response:', p)

            if p.payload.endswith(b'\x06\x42\x48\x12\x4A\x7F\x2C\x48\x47\xB9\xDE\x04\xA9\x01\x00\x06\xD5'):
                addr = list(multiord(p.payload[2:8]))
                break
        self.bt.end_scan()

        ## connect and wait for status event
        conn_pkt = self.bt.connect(addr)
        self.conn = multiord(conn_pkt.payload)[-1]
        self.bt.wait_event(3, 0)

        ## get firmware version
        fw = self.read_attr(0x17)
        _, _, _, _, v0, v1, v2, v3 = unpack('BHBBHHHH', fw.payload)
        print('firmware version: %d.%d.%d.%d' % (v0, v1, v2, v3))

        self.old = (v0 == 0)

        if self.old:
            ## don't know what these do; Myo Connect sends them, though we get data
            ## fine without them
            self.write_attr(0x19, b'\x01\x02\x00\x00')
            self.write_attr(0x2f, b'\x01\x00')
            self.write_attr(0x2c, b'\x01\x00')
            self.write_attr(0x32, b'\x01\x00')
            self.write_attr(0x35, b'\x01\x00')

            ## enable EMG data
            self.write_attr(0x28, b'\x01\x00')
            ## enable IMU data
            self.write_attr(0x1d, b'\x01\x00')

            ## Sampling rate of the underlying EMG sensor, capped to 1000. If it's
            ## less than 1000, emg_hz is correct. If it is greater, the actual
            ## framerate starts dropping inversely. Also, if this is much less than
            ## 1000, EMG data becomes slower to respond to changes. In conclusion,
            ## 1000 is probably a good value.
            C = 1000
            emg_hz = 50
            ## strength of low-pass filtering of EMG data
            emg_smooth = 100

            imu_hz = 50

            ## send sensor parameters, or we don't get any data
            self.write_attr(0x19, pack('BBBBHBBBBB', 2, 9, 2, 1, C, emg_smooth, C // emg_hz, imu_hz, 0, 0))

        else:
            name = self.read_attr(0x03)
            print('device name: %s' % name.payload)

            ## enable IMU data
            self.write_attr(0x1d, b'\x01\x00')
            ## enable on/off arm notifications
            self.write_attr(0x24, b'\x02\x00')

            # self.write_attr(0x19, b'\x01\x03\x00\x01\x01')
            self.start_raw()

        ## add data handlers
        def handle_data(p):
            if (p.cls, p.cmd) != (4, 5): return            
            c, attr, typ = unpack('BHB', p.payload[:4])
            pay = p.payload[5:]

            if attr == 0x27:
                vals = unpack('8HB', pay)
                ## not entirely sure what the last byte is, but it's a bitmask that
                ## seems to indicate which sensors think they're being moved around or
                ## something
                emg = vals[:8]
                moving = vals[8]

                data = list(vals[:8])
                data.append(datetime.timestamp(datetime.now()))
                print('data:')
                print(data)
                if data != None:
                    self._data_emg.extend([data])
                # self._data_emg = pd.DataFrame(np.insert(self._data_emg.values, len(self._data_emg.index), values=vals[:8], axis=0))
                # self._temp = pd.DataFrame(vals[:8], columns=['emg-1', 'emg-2', 'emg-3', 'emg-4', 'emg-5', 'emg-6', 'emg-7', 'emg-8'])

                self.on_emg(emg, moving)
            elif attr == 0x1c:
                vals = unpack('10h', pay)
                quat = vals[:4]
                acc = vals[4:7]
                gyro = vals[7:10]
                print('quat:' + str(quat))
                print('accelerometer:' + str(acc))
                print('gyro:' + str(gyro))
                
                data = list(vals[:10])
                data.append(datetime.timestamp(datetime.now()))
                print('data:')
                print(data)
                if data != None:
                    self._data_motion.extend([data])
                # self._data_motion = pd.DataFrame(np.insert(self._data_motion.values, len(self._data_motion.index), values=vals[:10], axis=0))
                self.on_imu(quat, acc, gyro)
            # elif attr == 0x23:
            #     typ, val, xdir = unpack('3B', pay)

            #     if typ == 1: # on arm
            #         self.on_arm(Arm(val), XDirection(xdir))
            #     elif typ == 2: # removed from arm
            #         self.on_arm(Arm.UNKNOWN, XDirection.UNKNOWN)
            #     elif typ == 3: # pose
            #         self.on_pose(Pose(val))
            else:
                print('data with unknown attr: %02X %s' % (attr, p))
            # print('Length emg:' + str(len(self._data_emg.index)) + 'Length motion:' + str(len(self._data_motion.index)))

            # if self._Frame_Limit < len(self._data_emg.index) and self._Frame_Limit < len(self._data_motion.index):
            #     print('Frame received')
            #     self._init_frames()
                

        self.bt.add_handler(handle_data)


    def write_attr(self, attr, val):
        if self.conn is not None:
            self.bt.write_attr(self.conn, attr, val)

    def read_attr(self, attr):
        if self.conn is not None:
            return self.bt.read_attr(self.conn, attr)
        return None

    def disconnect(self):
        if self.conn is not None:
            self.bt.disconnect(self.conn)

    def start_raw(self):
        '''Sending this sequence for v1.0 firmware seems to enable both raw data and
        pose notifications.
        '''

        self.write_attr(0x28, b'\x01\x00')
        self.write_attr(0x19, b'\x01\x03\x01\x01\x00')
        self.write_attr(0x19, b'\x01\x03\x01\x01\x01')

    def mc_start_collection(self):
        '''Myo Connect sends this sequence (or a reordering) when starting data
        collection for v1.0 firmware; this enables raw data but disables arm and
        pose notifications.
        '''

        self.write_attr(0x28, b'\x01\x00')
        self.write_attr(0x1d, b'\x01\x00')
        self.write_attr(0x24, b'\x02\x00')
        self.write_attr(0x19, b'\x01\x03\x01\x01\x01')
        self.write_attr(0x28, b'\x01\x00')
        self.write_attr(0x1d, b'\x01\x00')
        self.write_attr(0x19, b'\x09\x01\x01\x00\x00')
        self.write_attr(0x1d, b'\x01\x00')
        self.write_attr(0x19, b'\x01\x03\x00\x01\x00')
        self.write_attr(0x28, b'\x01\x00')
        self.write_attr(0x1d, b'\x01\x00')
        self.write_attr(0x19, b'\x01\x03\x01\x01\x00')

    def mc_end_collection(self):
        '''Myo Connect sends this sequence (or a reordering) when ending data collection
        for v1.0 firmware; this reenables arm and pose notifications, but
        doesn't disable raw data.
        '''

        self.write_attr(0x28, b'\x01\x00')
        self.write_attr(0x1d, b'\x01\x00')
        self.write_attr(0x24, b'\x02\x00')
        self.write_attr(0x19, b'\x01\x03\x01\x01\x01')
        self.write_attr(0x19, b'\x09\x01\x00\x00\x00')
        self.write_attr(0x1d, b'\x01\x00')
        self.write_attr(0x24, b'\x02\x00')
        self.write_attr(0x19, b'\x01\x03\x00\x01\x01')
        self.write_attr(0x28, b'\x01\x00')
        self.write_attr(0x1d, b'\x01\x00')
        self.write_attr(0x24, b'\x02\x00')
        self.write_attr(0x19, b'\x01\x03\x01\x01\x01')

    def vibrate(self, length):
        if length in xrange(1, 4):
            ## first byte tells it to vibrate; purpose of second byte is unknown
            self.write_attr(0x19, pack('3B', 3, 1, length))


    def add_emg_handler(self, h):
        self.emg_handlers.append(h)

    def add_imu_handler(self, h):
        self.imu_handlers.append(h)

    def add_pose_handler(self, h):
        self.pose_handlers.append(h)

    def add_arm_handler(self, h):
        self.arm_handlers.append(h)


    def on_emg(self, emg, moving):
        for h in self.emg_handlers:
            h(emg, moving)

    def on_imu(self, quat, acc, gyro):
        for h in self.imu_handlers:           
            h(quat, acc, gyro)

    def on_pose(self, p):
        for h in self.pose_handlers:
            h(p)

    def on_arm(self, arm, xdir):
        for h in self.arm_handlers:
            h(arm, xdir)


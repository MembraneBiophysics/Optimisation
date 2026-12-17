#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Jul 26 18:12:43 2023
// Imperial College London - Department of Chemistry
// Mini Spectrometer
@author: Nick Brooks / Ziyan Wu / Niall McIntyre
"""

import serial
import serial.tools.list_ports

def setUpSerialPort(serialport):
    '''
    Sets up the serial connection between the computer (controlled via Jupyter) and the Arduino microcontroller
    '''
    global ser #setting up ser as a global variable
    setupstring = ''
    ser = serial.Serial(serialport, baudrate=115200, timeout=2) #then updates ser to take into account serial port
    print ('Connected to '+serialport+'\n')
    for i in range(3):
        b = ser.readline() #used if know input terminated with EOL characteres
        readstring = b.decode("utf-8")
        setupstring+=readstring
    print(setupstring)
    
def setWhiteLightBrightness(brightness):
    global ser
    writestring = '<T'+str(brightness)+'>'
    bytestowrite = writestring.encode()
    ser.write(bytestowrite)
    b = ser.readline()
    readstring = b.decode("utf-8")
    print('White LED brightness set to '+readstring[29:])

def setIntegrationTime(inttime):
    global ser
    inttime = max(0, inttime)
    inttime = min(4000, inttime)
    writestring = '<E'+str(inttime)+'>'
    bytestowrite = writestring.encode()
    ser.write(bytestowrite)
    b = ser.readline()
    readstring = b.decode("utf-8")
    print('Integration time set to '+readstring[18:])

def setGain(gain):
    global ser
    if (gain<=0.5):
        gainCode = 0
    elif (gain<=1):
        gainCode = 1
    elif (gain<=2):
        gainCode = 2
    elif (gain<=4):
        gainCode = 3
    elif (gain<=8):
        gainCode = 4
    elif (gain<=16):
        gainCode = 5
    elif (gain<=32):
        gainCode = 6
    elif (gain<=64):
        gainCode = 7
    elif (gain<=128):
        gainCode = 8
    elif (gain<=256):
        gainCode = 9
    elif (gain<=512):
        gainCode = 10
    else:
        gainCode = 10

    writestring = '<G'+str(gainCode)+'>'
    bytestowrite = writestring.encode()
    ser.write(bytestowrite)
    b = ser.readline()
    readstring = b.decode("utf-8")
    print('Gain set to '+readstring[6:])

def readAll():
    global ser

    nm415 = 0
    nm445 = 0
    nm480 = 0
    nm515 = 0
    nm555 = 0
    nm590 = 0
    nm630 = 0
    nm680 = 0
    full = 0
    NIR = 0

    datastring = ''
    writestring = '<R>'
    bytestowrite = writestring.encode()
    ser.write(bytestowrite)
    
    
    
    
    b = ser.readline()
    readstring = b.decode("utf-8")
    datastring+=readstring
    nm415 = float(readstring[16:])
    
    
    b = ser.readline()
    readstring = b.decode("utf-8")
    datastring+=readstring
    nm445 = float(readstring[16:])

    b = ser.readline()
    readstring = b.decode("utf-8")
    datastring+=readstring
    nm480 = float(readstring[16:])

    b = ser.readline()
    readstring = b.decode("utf-8")
    datastring+=readstring
    nm515 = float(readstring[16:])

    b = ser.readline()
    readstring = b.decode("utf-8")
    datastring+=readstring
    nm555 = float(readstring[16:])

    b = ser.readline()
    readstring = b.decode("utf-8")
    datastring+=readstring
    nm590 = float(readstring[16:])

    b = ser.readline()
    readstring = b.decode("utf-8")
    datastring+=readstring
    nm630 = float(readstring[16:])

    b = ser.readline()
    readstring = b.decode("utf-8")
    datastring+=readstring
    nm680 = float(readstring[16:])

    b = ser.readline()
    readstring = b.decode("utf-8")
    datastring+=readstring
    full = float(readstring[16:])

    b = ser.readline()
    readstring = b.decode("utf-8")
    datastring+=readstring
    NIR = float(readstring[16:])

    #print(datastring)
    
    
    return [nm415, nm445, nm480, nm515, nm555, nm590, nm630, nm680, full, NIR]


"""
Created on Wed Jul 26 18:12:43 2023
// Imperial College London - Department of Chemistry
// Pump Control
@author: Ziyan Wu
"""

from connect import *
from datetime import datetime
from pathlib import Path
import os 
import time
from datetime import date
from IPython.display import clear_output

# Define the pump and the command, - check connect.py for all the commands.
# Connect to the syringe pump 
# get open port info
portinfo = getOpenPorts() 
# MUST set baudrate in pump "System Settings", and MUST match this rate:
baudrate=38400
# initiate Connection object with first open port
conn = Connection(port=str(portinfo[0]),baudrate=baudrate, multipump=True)

class Pump(object):
    '''
    Description:
        class used to control pumps
        to make multiple commands to pumps go faster, it keeps the connection open untill told otherwise with self.end() method
        also relies on the connect.py import, like everything in this project

    Parameters:
        port (str): COM port to which pump is connected e.g. "COM7"
    
    '''
    def __init__(self, port, communication_rate = 38400):
    #   def __init__(self, port, time, communication_rate = 38400)
        self.port = port
        self.baudrate = communication_rate
        self.con = Connection(self.port, self.baudrate)
        self.con.openConnection()
        #self.con.time
 
#Pumpnum: 0:both pumps, 1:pump 1, 2: pump 2

    def run(self,PumpNum): 
        self.con.startPump(PumpNum)

    def pause(self,PumpNum):      #pause
        self.con.pausePump(PumpNum)

    def stop(self,PumpNum):
        self.con.stopPump(PumpNum)
    
    def units(self, units):    #options for unit see below
        self.con.setUnits(units) 

    def rate(self, rate):   #the unit is the same as above
        self.con.setRate(rate) 

    def volume(self, volume):   
        self.con.setVolume(volume) 
    
    def diameter(self, diameter):   #diameter of the syringe pumps
        self.con.setDiameter(diameter)
    
    def timer(self,timer):
        self.con.setTime(timer)

    def getPumpStatus(self):
        return self.con.getPumpStatus()

    def getParameters(self):
        reponse = self.con.getParameters()
        return reponse
    
    def restart(self):
        self.con.restartPump

    def changePump(self,PumpNum):
        self.con.changePump(PumpNum)
    
    def close(self):
        self.con.closeConnection()
# End connection section

def pump_tester(baudrate = 38400): 

    pump_dic = {} #pump machine dict
    ports = getOpenPorts() #from connect.py
    print("available COM ports are:", ports)
    for i in ports:
        pump = Pump(i, baudrate) #i 是/dev/cu.usbserial-1110 
        PumpNum = 1 or 2 # the two pump in one machine
        pump.run(1) # pump.run define below
        time.sleep(1)
        pump.stop(1) #can check if the pump is connected, pump,stop define below
        print("this was port:", i)
        connected_input = input("Is it connected to a pump? (enter for yes, any button for no):")
        if connected_input == "":
            print("it is pump machine:")
            #pump_number = input()
            #pump_dic.update({str(pump_number):str(i)})
            pump_mac = input() #pump machine
            pump_dic.update({str(pump_mac):str(i)})
    return pump_dic


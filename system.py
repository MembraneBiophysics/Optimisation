"""
Created on Wed Jul 26 18:12:43 2023
// Imperial College London - Department of Chemistry - MBG
@author: Ziyan Wu
"""

import serial
import serial.tools.list_ports
from connect import *
from dualpump_control import *
from adafruit import *
from pathlib import Path
import os 
import time
from datetime import date
from datetime import datetime
import pandas as pd
from scipy.optimize import curve_fit 
from scipy import interpolate
from pylab import *
from math import *

from IPython.display import display, clear_output
import subprocess
import sys
import matplotlib.pyplot as plt


import threading
import pandas as pd
import numpy as np
import queue
from queue import Queue, Empty

'''
Part 1: This part introduce the commands for controlling the pumps. 
        All the codes can be rewrote depends on the type and numbers of pumps that would be used in the experiment
        Pump or pump name means the pump machine
        pump number means the individual pump of each pump machine (if one pump has multiple pumps)
'''
def pump_machine():
    global pump_a,pump_b
    x = pump_dictionary = pump_tester()
    if 'a' in x:
        pump_a = Pump(x['a'], 38400)
    if 'b' in x:
        pump_b = Pump(x['b'], 38400)

    
    
def change_parameter_pump(pump, value,units,diameter,volume,rate):
    if pump == 'a':
        pump_a.changePump(value)

        pump_a.units(units)
        pump_a.diameter(diameter)  
        pump_a.volume(volume)      
        pump_a.rate(rate)  
     
    elif pump == 'b': 
        pump_b.changePump(value)
     
        pump_b.units(units)
        pump_b.diameter(diameter)  
        pump_b.volume(volume)      
        pump_b.rate(rate)  

def Run(value):
    pump_a.run(value)

def Stop(value):
    pump_a.stop(value)
    
def Pause(value):
    pump_a.pause(value)
    
    
def Run(pump, value):
    if pump == 'a':
        pump_a.run(value)
    elif pump == 'b':
        pump_b.run(value)
    elif pump == 'all':
        pump_a.run(value)
        pump_b.run(value)
    else:
        print("Invalid pump selection")

def Stop(pump,value):
    if pump == 'a':
        pump_a.stop(value)
    elif pump == 'b':
        pump_b.stop(value)
    elif pump == 'all':
        pump_a.stop(value)
        pump_b.stop(value)
    else:
        print("Invalid pump selection")
        
def Pause(pump,value):
    if pump == 'a':
        pump_a.pause(value)
    elif pump == 'b':
        pump_b.pause(value)
    elif pump == 'all':
        pump_a.pause(value)
        pump_b.pause(value)
    else:
        print("Invalid pump selection")
        
def set_and_run_pump(rate, pump_name, pump_number):
   # pump.changePump(pump_number)
    #pump.rate(rate)

    if rate <= 0:
        Stop(pump_name, pump_number)
    else:
        Run(pump_name, pump_number)

def change_rate(pump,value,rate):
    if pump == 'a':
        pump_a.changePump(value)

        pump_a.rate(rate)  
     
    elif pump == 'b': 
        pump_b.changePump(value)
        
        pump_b.rate(rate)  
    
    
'''
Part 2: Measuring the enzymatic reaction with multiple steps.
        The goal of the experiment is to study the effect of changing enzyme concentration on vesicles release cargo. 
        In this experiment, you can set how many steps you want for each repeat. 
        The concentration of limiting reactant (in this case is the enzyme) needs to be calculated first and input for each step in order to adjust the flow rate.
        The concentration of excess reactant (in this case is the vesicle) should be always the same to prevent confouding variables and ensure reliable comparisons between different repeats.
        
'''
def one_spects(sleep_time,buffer_wash,load_chemical_time,measuretime,initial_concentration_vesicle,initial_concentration_enzyme,Final_concentration_vesicle,filename,folder_name,folder_path,num_steps,num_runs,overall_flow_rate):
   # change_rate('a', 1,400)
   # change_rate('b',1, 10)  
   # change_rate('a', 2,400)
   # change_rate('b',2, 400)                             
    # Set up lists to store the step times and rates
    buffer_washes =[]
    load_chemical_times = []
    change_times = []
    #frrs_pump_a = []                
    Final_concentrations_for_each_step = []
    
    step_rates_pumpa1 = []
    step_rates_pumpa2 = []
    step_rates_pumpb1 = []
    step_rates_pumpb2 = []
    measuretimes = []

    frr_pump = float(input(f'flow rate ratio pump machine b/a :'))

    for step in range(1, num_steps + 1):
        #load_chemical_time = 45
        change_time= 10

        Final_concentration_for_each_step = float(input(f'Final_concentration of Enzyme for step {step} :'))
        
        
        step_rate_pumpa1 = (Final_concentration_vesicle / initial_concentration_vesicle) * overall_flow_rate
        step_rate_pumpa2 = overall_flow_rate * (1-frr_pump) - step_rate_pumpa1
        step_rate_pumpb1 = (Final_concentration_for_each_step / initial_concentration_enzyme) * overall_flow_rate
        step_rate_pumpb2 = overall_flow_rate * frr_pump - step_rate_pumpb1 #sample
        
        
        buffer_washes.append(buffer_wash)
        load_chemical_times.append(load_chemical_time)
        change_times.append(change_time)
        #frrs_pump_a.append(frr_pump_a)                  
        Final_concentrations_for_each_step.append(Final_concentration_for_each_step)                  

                          
        step_rates_pumpa1.append(step_rate_pumpa1)
        step_rates_pumpa2.append(step_rate_pumpa2)
        step_rates_pumpb1.append(step_rate_pumpb1)
        step_rates_pumpb2.append(step_rate_pumpb2)
        
        measuretimes.append(measuretime)
      
    # Set how many times the entire experiment will run
   # num_runs = int(input('Enter the number of times to run the entire experiment:'))
    #i = 0
   # for loop_num in range(1, num_runs + 1):
    for count in range (num_runs):
        count += 1
        file_base_name = f'{filename}_{count}'
        start_time = time.time()  
        path = os.path.join(folder_path, f"{filename}_{count}.txt")
    
    
        F1_list, F2_list, F3_list, F4_list, F5_list, F6_list, F7_list, F8_list = ([] for _ in range(8))
        plot_start = time.time()
        time_list = [] 
        
        loopstop = True
        plt.ion()  
        
        while loopstop:

            
            time.sleep(sleep_time)
            #setWhiteLightBrightness(150)
            plot_current=time.time()
            t = int(plot_current - plot_start)
            time_list.append(t)
            
            plt.figure(figsize=(10, 8))
            # Get intensity values for each source and append to corresponding list
            y = readAll()
            F1_list.append(y[0])
            F2_list.append(y[1])
            F3_list.append(y[2])
            F4_list.append(y[3])
            F5_list.append(y[4])
            F6_list.append(y[5])
            F7_list.append(y[6])
            F8_list.append(y[7])

            
           # plt.plot(time_list,F1_list, ls='', marker = 'x',label='415')
           # plt.plot(time_list,F2_list, ls='', marker = 'o', label='445')
           # plt.plot(time_list,F3_list, ls='', marker = '+',label='480')
            plt.plot(time_list,F4_list, ls='', marker = 's',color='Cyan',label='515')
          #  plt.plot(time_list,F5_list, ls='', marker = 'D', label='555')
            #plt.plot(time_list,F6_list, ls='', marker = 'P', label='590')
            #plt.plot(time_list,F7_list, ls='', marker = 'H', label='630')
            #plt.plot(time_list,F8_list, ls='', marker = '*', label='690')

            
            plt.legend()
            plt.legend(bbox_to_anchor=(1.02, 1), loc='upper left')
            plt.xlabel('Time')
            plt.ylabel('Intensity')
            plt.title(filename)
            plt.gca().set_facecolor('white')
            plt.gcf().set_facecolor('white')

            print(y)
            #setWhiteLightBrightness(0)
            # Find the next available file number in the directory
            plot_file_name = file_base_name + '.png'
            plot_file_path = os.path.join(folder_path, plot_file_name)
            # Save the plot with the updated file name in the current date folder
            plt.savefig(plot_file_path)


        # Print and save x and y values
            data_str = "\n".join([f"{x}, {F1}, {F2}, {F3}, {F4}, {F5}, {F6}, {F7}, {F8}" for x, F1, F2, F3, F4, F5, F6, F7, F8 in zip(time_list, F1_list, F2_list, F3_list, F4_list, F5_list, F6_list, F7_list, F8_list)])
            data_file_name = file_base_name + '.txt'
            data_file_path = os.path.join(folder_path, data_file_name)
            with open(data_file_path, 'w') as f:
                    f.write(data_str)

            # Show the plot and pause briefly to update the window
            clear_output(wait=1)
            plt.show()
            
            
            current_time = time.time()
            elapsed_buffer_time = current_time - start_time  
            
                
            for step in range(num_steps):
         
                #Step 1: Load buffer to wash channels 
                if elapsed_buffer_time < sum(buffer_washes[:step+1]) +sum(change_times[:step+0])+ sum(load_chemical_times[:step+0])+sum(measuretimes[:step+0]):
                   # Run('a',2)
                    Run('b',2)
                    break
                
                #Step 2: Change flow rate of pumps 
                elif elapsed_buffer_time < sum(buffer_washes[:step+1]) + sum(change_times[:step+1])+ sum(load_chemical_times[:step+0])+sum(measuretimes[:step+0]):
                    Stop('a',0)
                    Stop('b',0)
                    change_rate('a', 1,step_rates_pumpa1[step])
                    change_rate('a', 2,step_rates_pumpa2[step])
                    change_rate('b', 1,step_rates_pumpb1[step])
                    change_rate('b', 2,step_rates_pumpb2[step])  
                    break

                #Step 3: Load all the reactants and mix on chips        
                elif elapsed_buffer_time < sum(buffer_washes[:step+1]) +sum(change_times[:step+1])+ sum(load_chemical_times[:step+1])+sum(measuretimes[:step+0]):
                    
                    set_and_run_pump(step_rates_pumpa1[step], 'a', 1)
                    set_and_run_pump(step_rates_pumpa2[step], 'a', 2)
                    set_and_run_pump(step_rates_pumpb1[step], 'b', 1)
                    set_and_run_pump(step_rates_pumpb2[step], 'b', 2)
                             
                    break

                #Step 4: Measurement starts      
                elif elapsed_buffer_time < sum(buffer_washes[:step+1]) +sum(change_times[:step+1])+ sum(load_chemical_times[:step+1]) + sum(measuretimes[:step+1]):
                    pump_a.pause(0)
                    pump_b.pause(0)
                    break
                        
          
                        
            if elapsed_buffer_time > sum(buffer_washes) +sum(change_times)+ sum(load_chemical_times) + sum(measuretimes):
                pump_a.stop(0)
                pump_b.stop(0)
                loopstop = True
                start_time = time.time() #restart time and loop
                break

    print ('experiment done')
    


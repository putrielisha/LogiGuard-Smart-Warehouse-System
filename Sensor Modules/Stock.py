import time
import Adafruit_BBIO.ADC as ADC
from Adafruit_BBIO.SPI import SPI
import Adafruit_BBIO.GPIO as GPIO
import socketio

ADC.setup()

sio = socketio.Client()

@sio.event
def connect():
    print('Connection established.')

@sio.event
def disconnect():
    print('Disconnected from server.')

while True:
    try:
        sio.connect('http://192.168.0.178:5000')
        break
    except:
        print("Try to connect to the server.")


def BarGraph2Init():
    GPIO.setup("P9_14", GPIO.OUT)  
    GPIO.setup("P9_12", GPIO.OUT)
    GPIO.output("P9_14", GPIO.HIGH)
    GPIO.output("P9_12", GPIO.HIGH)
    L_Spi1 = SPI(1, 0)  
    L_Spi1.mode = 0
    return L_Spi1


def BarGraphUpdate(L_Spi1, level):
    if level == 10:
        L_Spi1.writebytes([0x0F, 0xC0, 0xFF])  # All LEDs (red to green)
    elif level == 5:
        L_Spi1.writebytes([0x0F, 0x00, 0xC0])  # Half LEDs (red + yellow)
    elif level == 0:
        L_Spi1.writebytes([0x08, 0x00, 0x00])  # Only red LED
    else:
        L_Spi1.writebytes([0x00, 0x00, 0x00])  # LEDs off
        
previous_status = None
G_Spi1 = BarGraph2Init()

def emit_status(status):
    sio.emit('BBBW1Event', {"data" : status})

while True:
    DistanceCM = 0
    
    DigitalValue = ADC.read("P9_39")
    if DigitalValue != 0:
        AnalogVoltage = (DigitalValue * 1.8) * (2200 / 1200)
        DistanceCM = 29.988 * pow(AnalogVoltage, -1.173)
        
    if 0 <= DistanceCM < 50:
        print("Stocked")
        BarGraphUpdate(G_Spi1, 10)  
        current_status = "Stocked"
        
    elif 50 <= DistanceCM < 100:
        print("Low Stock")
        BarGraphUpdate(G_Spi1, 5)   
        current_status = "Low Stock"
        
    else:
        print("Out-Of-Stock")
        BarGraphUpdate(G_Spi1, 0)  
        current_status = "Out-Of-Stock"
        
    if current_status != previous_status:
        print(f"Status changed to: {current_status}")
        emit_status(current_status)
        previous_status = current_status
    
    time.sleep(0.3)
       
    




    


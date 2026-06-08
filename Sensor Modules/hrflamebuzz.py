import socketio
import time
import Adafruit_BBIO.GPIO as GPIO
import Adafruit_BBIO.ADC as ADC
import Adafruit_BBIO.PWM as PWM
from Adafruit_BBIO.SPI import SPI

GPIO.setup('USR0', GPIO.OUT)
ADC.setup()
sio = socketio.Client()
PWM.start("P8_19", 50)  
PWM.set_duty_cycle("P8_19", 0)  

FLAME_SENSOR_PIN = "P9_37"  
BUZZER_PIN = "P8_19"

FLAME_THRESHOLD = 0.02

G_O = [0b00111100,
       0b01000010,
       0b10000001,
       0b10000001,
       0b10000001,
       0b10000001,
       0b01000010,
       0b00111100]

G_X = [0b10000001,
       0b01000010,
       0b00100100,
       0b00011000,
       0b00011000,
       0b00100100,
       0b01000010,
       0b10000001]

# Function to initialize the LED matrix
def LedMatrix8x8ClickInit():
    L_Spi1 = SPI(1, 0)
    L_Spi1.mode = 0
    L_Spi1.writebytes([0x09, 0x00])  # No decoding
    L_Spi1.writebytes([0x0A, 0x01])  # Intensity (brightness)
    L_Spi1.writebytes([0x0B, 0x07])  # Scan limit (8 digits)
    L_Spi1.writebytes([0x0C, 0x01])  # Normal operation
    print("LED Matrix Initialized.")
    return L_Spi1

# Function to print the display pattern on the LED matrix
def PrintDisplay(L_Spi1, displaylist):
    for i in range(8):
        L_Spi1.writebytes([i + 1, displaylist[i]])  # Corrected typo

    print("Display updated.")

G_Spi = LedMatrix8x8ClickInit()  # Initialize SPI and 8x8 LED matrix

@sio.event
def connect():
    print('Connection established.')

@sio.event
def disconnect():
    print('Disconnected from server.')

@sio.event
def alarm_buzzer():
    """Function to sound the buzzer in a repeating tone."""
    tones = [493.883, 987.767]  
    for tone in tones:
        PWM.set_frequency(BUZZER_PIN, tone)
        PWM.set_duty_cycle(BUZZER_PIN, 50)  
        time.sleep(0.5) 
    PWM.set_duty_cycle(BUZZER_PIN, 0)  

FireDetectionFlagStatus = 0

while True:
    try:
        sio.connect('http://192.168.0.178:5000')
        break
    except:
        print("Trying to connect to the server.")
        pass

try:        
    while True:
        try:
            # Read flame sensor value
            flame_value = ADC.read(FLAME_SENSOR_PIN)
            flame_voltage = flame_value * 0.25
            
            print("Flame Voltage: %.2f V" % flame_voltage)
            if flame_value > FLAME_THRESHOLD:
                sio.emit('BBBW2Event', {'data': FireDetectionFlagStatus})
                print("Flame detected! Sounding alarm...")
                PrintDisplay(G_Spi, G_O)
                alarm_buzzer()
            else:
                print("No flame detected. Alarm stopped.")
                PrintDisplay(G_Spi, G_X)
                PWM.set_duty_cycle(BUZZER_PIN, 0) 
            
        except:
            print('Unable to transmit data.')
            pass
        time.sleep(0.3)  
        
except KeyboardInterrupt: 
    print("Exiting...") 
    PWM.stop(BUZZER_PIN) 
    PWM.cleanup()
from gpiozero import Button
from gpiozero import OutputDevice
from gpiozero import LED
from time import sleep
from threading import Timer,Lock
import json 
from getpass import getpass
import paho.mqtt.client as mqtt
import logging 

logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
        )
TOPIC = "zigbee2mqtt/FRONT DOOR"

currentState = "DISARMED"
reed_switch = Button(17)
buzzer = OutputDevice(27)
red = LED(19)
green = LED(18)
green.on()
timer = None
state_lock = Lock()

def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Connected to MQTT!")
        client.subscribe(TOPIC)
    else:
        print("Connection Failed!", reason_code)
def on_message(client, userdata, message):
    print("ON_MESSAGE CALLED")
    logging.info("MQTT message recieved: %s", message.topic)
    data = json.loads(message.payload.decode())

    if data.get("contact") is False:
        logging.info("Door Opened")
        doorOpened()
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.username_pw_set("zigbee2mqtt", getpass("MQTT password: "))

client.on_connect = on_connect
client.on_message = on_message

client.connect("127.0.0.1")
#starting mqtt network activity
client.loop_start()
#function to tell the door has been opened
def doorOpened():
    global currentState,timer
    logging.info("doorOpened() was called")
    with state_lock:
        logging.info("Current state: %s", currentState)
     #if we are in ARMED mode
        if currentState == "ARMED":
            currentState = "ENTRY_DELAY"
            logging.info("Current state changed to ENTRY_DELAY")
            #start timer
            print("Door Detected! Starting 15 second timer")
            timer = Timer(15, triggerAlarm)
            timer.start()
        
def triggerAlarm(): 
    global currentState
    logging.info("triggerAlarm() was called")
    print("Timer callback executed!")
    with state_lock:
        print("Current State: ", currentState)
        if currentState == "ENTRY_DELAY":
            print("Door Opened")
            currentState = "ALARMING"
            logging.info("State changed to ALARMING")
            print("Buzzer ON")
            buzzer.on()
            red.blink()
            print("ATTN ALARMING")


#security system is active
securitySystem = "RUNNING"
#---------------------BEGIN LOOP-------------------------
while securitySystem == "RUNNING":
    code = input("Please enter PIN")
    if code == "999":
        with state_lock:
            if currentState == "DISARMED": 
                green.off()
                red.on()
                currentState = "ARMED"
                print("ARMED")
        #new state is armed
            else:
                if timer is not None:
                    timer.cancel()
                    timer = None
                currentState = "DISARMED"
                red.off()
                green.on()
                buzzer.off()
                print("DISARMED")
            #if code is not correct prompt user for code again
    else: 
        print("Invalid PIN.")  
        
                    
        sleep(0.2)
client.loop_stop()

    #---------------------------------END LOOP------------------------------

  



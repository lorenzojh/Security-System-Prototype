from gpiozero import Button
from gpiozero import OutputDevice
from gpiozero import LED
from time import sleep
from threading import Timer,Lock

currentState = "DISARMED"
reed_switch = Button(17)
buzzer = OutputDevice(27)
red = LED(19)
green = LED(18)
green.on()
timer = None
state_lock = Lock()

#function to tell the door has been opened
def doorOpened():
    global currentState,timer
    with state_lock:
     #if we are in ARMED mode
         if currentState == "ARMED":
            currentState = "ENTRY_DELAY"
            print("Door Detected! Starting 15 second timer")
            timer = Timer(15, triggerAlarm)
            timer.start()
        
def triggerAlarm(): 
    global currentState
    print("Timer callback executed!")
    with state_lock:
        print("Current State: ", currentState)
        if currentState == "ENTRY_DELAY":
            print("Door Opened")
            currentState = "ALARMING"
            print("Buzzer ON")
            buzzer.on()
            red.blink()
            print("ATTN ALARMING")
reed_switch.when_pressed = doorOpened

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
    #---------------------------------END LOOP------------------------------

  



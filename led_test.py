from gpiozero import LED
from time import sleep

green = LED(18)
red = LED(19)

print("Testing green")
green.on()
sleep(5)
green.off()

print("Testing red")
red.on()
sleep(5)
red.off()

green.close()
red.close()

# This program illustrates how to capture a single image and how to do further processing on it
# The image capture is part of a loop
# It uses openCV

import picamera
import picamera.array                           # This needs to be imported explicitly
import time
import cv2
import pytesseract
from PIL import Image
import RPi.GPIO as GPIO
import board
import adafruit_ht16k33.matrix

# Initialize the camera
camera = picamera.PiCamera()
camera.resolution = (1920,1088)
camera.vflip = False                            # Flip upside down or not
camera.hflip = False                             # Flip left-right or not


# Create an array to store a frame
rawframe = picamera.array.PiRGBArray(camera, size = (1920,1088))

BANNED_INGREDIENTS = ['CORN','PEANUTS', 'ONION', 'BLUE', 'WHEAT']
MOTOR_PIN = 17


GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)
GPIO.setup(MOTOR_PIN, GPIO.OUT)
GPIO.output(MOTOR_PIN, GPIO.LOW)

# Initialize I2C bus
i2c = board.I2C()

# Initialize the 8x8 LED matrix
matrix = adafruit_ht16k33.matrix.Matrix8x8(i2c)

# Set brightness (optional, 0-15)
matrix.brightness = 0.6

# Clear the display
matrix.fill(0)
matrix.show()
try:
        
        # Allow the camera to warm up
        time.sleep(1)
        print("Starting the main program")
        
        counter = 0
        
        # Loop
        # Capture an individual frame and put it in an array for processing
        #print("Showing 5 images consecutively. Press CTRL+C to interrupt.")
        while (counter < 1):

            print("Loop %d" % counter)

            # Capture a single frame and store it in the array we created before
            # Note that we chose the BGR format, since we will be passing this on to openCV
            camera.capture(rawframe, format = 'bgr')

            # Clear the rawframe in preparation for the next frame
            # This way, you can use the same rawframe for the next image capture if you need to
            # You need this if you want to place the camera.capture in a loop
            rawframe.truncate(0)

            
            # Create a numpy array representing the image   
            img_np = rawframe.array


            #-----------------------------------------------------
            # We will use numpy and OpenCV for image manipulations
            #-----------------------------------------------------

            # Convert for BGR to HSV color space, using openCV
            # The reason is that it is easier to extract colors in the HSV space
            # Note: this transformation is also why the format for the camera.capture was chosen to be BGR     
            #img_hsv = cv2.cvtColor(img_np, cv2.COLOR_BGR2HSV)
            #img_gray = cv2.cvtColor(img_np, cv2.COLOR_BGR2GRAY)


            # Show the images
            # The waitKey command is needed to force openCV to show the image; if the image does not show up, you can increase the number of ms (the argument of waitKey)
            cv2.imshow("Image in BGR", img_np)
            #cv2.imshow("Image in GRAY", img_gray)
            cv2.waitKey(250)
           
           
            # Save the first image to file
            if counter == 0:
                  filename = 'image_modified.jpg'
                  cv2.imwrite(filename, img_np)
                  print("  Image written to file " + filename)
                
                  
            # Update the loop counter
            counter = counter + 1
            time.sleep(1)
            
            image = Image.open("image_modified.jpg")
            text = pytesseract.image_to_string(image)

            print("This is the text detected: " + text)
            
            found = False
            for ingredient in BANNED_INGREDIENTS:
                if ingredient in text:
                    print("Allergen detected:", ingredient)
                    found = True

            if found:
                print("Dangerous: Allergen Found!")
                GPIO.output(MOTOR_PIN, GPIO.HIGH)
                time.sleep(0.4)  
                GPIO.output(MOTOR_PIN, GPIO.LOW)
                time.sleep(0.2)
                GPIO.output(MOTOR_PIN, GPIO.HIGH)
                time.sleep(0.4)  
                GPIO.output(MOTOR_PIN, GPIO.LOW)
                
                #eyes
                matrix[2,5] = 1
                matrix[3,5] = 1
                matrix[4,5] = 1
                matrix[2,2] = 1
                matrix[3,2] = 1
                matrix[4,2] = 1
                
                #frown
                matrix[7,1] = 1
                matrix[6,2] = 1
                matrix[6,3] = 1
                matrix[6,4] = 1
                matrix[6,5] = 1
                matrix[7,6] = 1
                matrix.show()
                time.sleep(3)
            else:
                print("Safe: No allergen detected.")
                GPIO.output(MOTOR_PIN, GPIO.HIGH)
                time.sleep(1)  
                GPIO.output(MOTOR_PIN, GPIO.LOW)
                #eyes
                matrix[2,5] = 1
                matrix[3,5] = 1
                matrix[4,5] = 1
                matrix[2,2] = 1
                matrix[3,2] = 1
                matrix[4,2] = 1
                #smile

                matrix[6,1] = 1
                matrix[7,2] = 1
                matrix[7,3] = 1
                matrix[7,4] = 1
                matrix[7,5] = 1
                matrix[6,6] = 1
                matrix.show()
                time.sleep(3)
        # After the while loop, clean up the resources
        cv2.destroyAllWindows()
        camera.close()
        
        matrix.fill(0)
        matrix.show()
        
# Quit the program when the user presses CTRL + C
except KeyboardInterrupt:
        # Clean up the resources
        cv2.destroyAllWindows()
        camera.close()                
        

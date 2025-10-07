import sounddevice as sd 
import numpy as np
import speech_recognition as sr
import RPi.GPIO as GPIO
import tkinter as tk
from threading import Thread

LED_PIN = 18                # LED connected to GPIO pin 18
DURATION = 3                # how long to record voice each time (in seconds)
SAMPLERATE = 44100          # audio sampling rate

def setup_gpio():
    # setup GPIO pin for output mode 
    GPIO.setmode(GPIO.BCM)
    GPIO.setup(LED_PIN, GPIO.OUT)

def setup_gui():
    # create a simple window for LED status
    root = tk.Tk()
    root.title("Voice-Controlled LED")
    
    # label to show LED ON/OFF status
    status_label = tk.Label(
        root, text="LED Status: OFF", font=("Helvetica", 18),
        bg="red", fg="white", width=20
    )
    status_label.pack(pady=20)
    return root, status_label

def update_gui(status_label, state):
    """change label text and color based on LED state"""
    if state == "on":
        status_label.config(text="LED Status: ON", bg="green")
    elif state == "off":
        status_label.config(text="LED Status: OFF", bg="red")


def listen_and_control_led(status_label):
    # recognizer for converting speech to text
    recognizer = sr.Recognizer()
    print("Say 'on' or 'off' to control the LED. Say 'exit' to quit.")

    while True:
        print("Listening...")

        # record the user's voice for a few seconds
        recording = sd.rec(int(DURATION * SAMPLERATE), samplerate=SAMPLERATE, channels=1)
        sd.wait()

        # convert numpy audio data to recognizer compatible format
        audio_data = sr.AudioData((recording * 32767).astype(np.int16).tobytes(), SAMPLERATE, 2)

        try:
            # recognize the speech and make it lowercase for matching
            text = recognizer.recognize_google(audio_data).lower()
            print("You said:", text)

            # check what user said and take action
            if "on" in text:
                GPIO.output(LED_PIN, GPIO.HIGH)
                update_gui(status_label, "on")
                print("LED ON ")

            elif "off" in text:
                GPIO.output(LED_PIN, GPIO.LOW)
                update_gui(status_label, "off")
                print("LED OFF ")

            elif "exit" in text:
                print("Exit")
                break

        except sr.UnknownValueError:
            print("Could not understand, please repeat.")
        except sr.RequestError as e:
            print("Speech service error:", e)

    # cleanup GPIO when done
    GPIO.cleanup()
    status_label.master.quit()


def main():
    # setup GPIO and GUI first
    setup_gpio()
    root, status_label = setup_gui()
    
    # run voice recognition in a separate thread so GUI doesn't freeze
    thread = Thread(target=listen_and_control_led, args=(status_label,))
    thread.start()
    
    # start the GUI main loop
    root.mainloop()

if __name__ == "__main__":
    main()

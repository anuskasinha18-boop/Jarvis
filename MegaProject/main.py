
import speech_recognition as sr
import sounddevice as sd
import webbrowser
import pyttsx3
import musicLibrary
import requests
import os
import pygame

from dotenv import load_dotenv
from gtts import gTTS
from client import aiProcess


# Load environment variables
load_dotenv()

# Initialize speech recognizer
recognizer = sr.Recognizer()

# Initialize text-to-speech engine
engine = pyttsx3.init()

# News API key
newsapi = os.getenv("NEWS_API_KEY")


# Text-to-speech using pyttsx3
def speak_old(text):
    engine.say(text)
    engine.runAndWait()


# Text-to-speech using Google TTS
def speak(text):
    try:
        tts = gTTS(text)
        tts.save("temp.mp3")

        pygame.mixer.init()
        pygame.mixer.music.load("temp.mp3")
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)

        pygame.mixer.music.unload()
        pygame.mixer.quit()

    except Exception as e:
        print("Speech error:", e)

    finally:
        if os.path.exists("temp.mp3"):
            os.remove("temp.mp3")


# Record audio without PyAudio
def listen_audio(duration):
    sample_rate = 16000

    print("Listening...")

    recording = sd.rec(
        int(duration * sample_rate),
        samplerate=sample_rate,
        channels=1,
        dtype="int16"
    )

    sd.wait()

    audio_bytes = recording.tobytes()

    return sr.AudioData(
        audio_bytes,
        sample_rate,
        2
    )


# Process recognized commands
def processCommand(c):

    command = c.lower().strip()

    print("Processing command:", command)

    # Open websites
    if "open google" in command:
        webbrowser.open("https://google.com")

    elif "open facebook" in command:
        webbrowser.open("https://facebook.com")

    elif "open youtube" in command:
        webbrowser.open("https://youtube.com")

    elif "open linkedin" in command:
        webbrowser.open("https://linkedin.com")

    # Play music
    elif command.startswith("play "):
        song = command.replace("play ", "", 1).strip()

        if song in musicLibrary.music:
            link = musicLibrary.music[song]
            webbrowser.open(link)
        else:
            speak("Sorry, I could not find that song.")

    # Fetch news
    
   
    elif "news" in command:

        print("Fetching latest Indian news...")

        try:
            if not newsapi:
                print("NEWS_API_KEY is missing.")
                speak_old("News API key is missing.")
                return

            response = requests.get(
            "https://newsapi.org/v2/everything",
            params={
            "q": "India OR world OR technology",
            "language": "en",
            "sortBy": "publishedAt",
            "pageSize": 5,
            "apiKey": newsapi
    },
    timeout=15
)

            data = response.json()

            print("API Status:", response.status_code)
            print("API Message:", data.get("message"))
            print("Total Results:", data.get("totalResults"))

            if response.status_code != 200:
                print("API Error:", data)
                speak_old("The news service returned an error.")
                return

            articles = data.get("articles", [])

            if not articles:
                speak_old("No news articles are currently available.")
                return

            speak("Here are the latest headlines.")

            for article in articles[:5]:
                title = article.get("title")

                if title and title != "[Removed]":
                    print("News:", title)
                    speak(title)

        except requests.exceptions.Timeout:
            print("News request timed out.")
            speak_old("The news service is taking too long.")

        except requests.exceptions.RequestException as e:
            print("Connection error:", e)
            speak_old("I cannot connect to the news service.")

        except Exception as e:
            print("News error:", e)
            speak_old("Something went wrong while fetching the news.")



    # Send other commands to Groq AI
    else:
        try:
            output = aiProcess(c)
            print("Jarvis:", output)
            speak(output)

        except Exception as e:
            print("AI error:", e)
            speak("Sorry, I could not process that request.")


# Main program

if __name__ == "__main__":

    speak("Initializing Jarvis.")

    active = False

    while True:

        try:
            if not active:
                print("\nWaiting for wake word...")

                audio = listen_audio(3)
                word = recognizer.recognize_google(audio)

                print("Heard:", word)

                if "jarvis" in word.lower():
                    active = True
                    speak("Yes, how can I help you?")

            else:
                print("\nListening for your command...")

                audio = listen_audio(8)
                command = recognizer.recognize_google(audio)

                command = command.lower().strip()

                print("You:", command)

                if any(word in command.split() for word in ["goodbye", "exit", "shutdown"]):
                    speak("Goodbye! It was nice talking to you.")
                    active = False
                    break

                elif command:
                    processCommand(command)

        except sr.UnknownValueError:
            print("Sorry, I couldn't understand.")

        except sr.RequestError as e:
            print("Speech recognition error:", e)

        except KeyboardInterrupt:
            print("\nJarvis shutting down.")
            break

        except Exception as e:
            print("Error:", e)

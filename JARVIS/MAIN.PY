import speech_recognition as sr
import webbrowser
import pyttsx3
import time
import music_library
import requests
import json

recognizer = sr.Recognizer()
newsapi = "03552af93e5c4d55aedb199cfd841e98"
USER_NAME = None

# Line 12-23: NEW - Reinitialize engine EVERY TIME
def speak(text):
    """
    FIXED speak function - Reinitializes engine each time
    This solves the pyttsx3 bug where it stops working after first call
    """
    print(f"🔊 Jarvis speaking: {text}")
    
    try:
        # Create NEW engine for EACH speech (solves the bug)
        engine = pyttsx3.init()
        
        # Set voice properties
        voices = engine.getProperty('voices')
        if len(voices) > 0:
            engine.setProperty('voice', voices[0].id)
        engine.setProperty('rate', 150)
        engine.setProperty('volume', 1.0)
        
        # Speak and wait
        engine.say(text)
        engine.runAndWait()
        
        # Clean up engine
        engine.stop()
        del engine
        
    except Exception as e:
        print(f"❌ Speech error: {e}")

def get_user_name():
    """
    Asks for user's name
    """
    global USER_NAME
    
    try:
        speak("Hello! I'm Jarvis. What's your name?")
        print("\n🤖 Jarvis: Hello! I'm Jarvis. What's your name?")
        
        with sr.Microphone() as source:
            print("👂 Listening for your name...")
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = recognizer.listen(source, timeout=10, phrase_time_limit=5)
        
        name = recognizer.recognize_google(audio)
        print(f"👤 You said: '{name}'")
        
        name = name.title()
        USER_NAME = name
        
        speak(f"Nice to meet you, {name}! You can call me anytime by saying Jarvis.")
        print(f"✅ Name saved: {name}")
        
        return name
    
    except sr.WaitTimeoutError:
        speak("I didn't hear anything. I'll call you User for now.")
        print("⏱️  Timeout - No name heard")
        USER_NAME = "User"
        return "User"
    
    except sr.UnknownValueError:
        speak("I couldn't understand your name. I'll call you User for now.")
        print("❓ Couldn't understand name")
        USER_NAME = "User"
        return "User"
    
    except Exception as e:
        speak("Sorry, there was an error. I'll call you User for now.")
        print(f"❌ Error getting name: {e}")
        USER_NAME = "User"
        return "User"

def processcommand(c):
    """
    Process voice commands
    """
    print(f"\n>>> Processing command: '{c}'")
    
    if "open google" in c.lower():
        speak("Opening Google")
        webbrowser.open("https://google.com")
    
    elif "open linkedin" in c.lower():
        speak("Opening LinkedIn")
        webbrowser.open("https://www.linkedin.com/")
    
    elif "open youtube" in c.lower():
        speak("Opening YouTube")
        webbrowser.open("https://www.youtube.com/")
    
    elif "news" in c.lower():
        try:
            speak("Fetching the latest news")
            print("\n" + "="*60)
            print("FETCHING NEWS FROM API")
            print("="*60)
            
            url = f"https://newsapi.org/v2/top-headlines?country=in&apiKey={newsapi}"
            print(f"API URL: {url}")
            
            r = requests.get(url, timeout=10)
            print(f"Status Code: {r.status_code}")
            print(f"\nFull API Response:")
            print(json.dumps(r.json(), indent=2))
            
            if r.status_code == 200:
                data = r.json()
                
                print(f"\nAPI Status: {data.get('status')}")
                print(f"Total Results: {data.get('totalResults', 0)}")
                
                if data.get('status') == 'ok':
                    articles = data.get('articles', [])
                    print(f"Articles found: {len(articles)}")
                    
                    if not articles or len(articles) == 0:
                        print("\nNo Indian news found, trying US news...")
                        speak("No Indian news available, fetching US headlines")
                        
                        url_us = f"https://newsapi.org/v2/top-headlines?country=us&apiKey={newsapi}"
                        r_us = requests.get(url_us, timeout=10)
                        
                        if r_us.status_code == 200:
                            data = r_us.json()
                            articles = data.get('articles', [])
                            print(f"US articles found: {len(articles)}")
                    
                    if articles and len(articles) > 0:
                        speak("Here are the top 5 news headlines")
                        
                        print("\n" + "="*60)
                        print("HEADLINES:")
                        print("="*60)
                        
                        for i in range(min(5, len(articles))):
                            article = articles[i]
                            title = article.get('title')
                            source = article.get('source', {}).get('name', 'Unknown')
                            
                            if title:
                                if " - " in title:
                                    title = title.split(" - ")[0]
                                
                                print(f"\n{i+1}. {title}")
                                print(f"   Source: {source}")
                                
                                speak(f"Headline {i+1}. {title}")
                                time.sleep(0.3)
                        
                        print("\n" + "="*60)
                        speak("Those were the top headlines")
                    
                    else:
                        speak("Sorry, no news articles available right now")
                        print("No articles found")
                
                else:
                    error_message = data.get('message', 'Unknown error')
                    speak("Sorry, news API error")
                    print(f"API Error: {error_message}")
            
            elif r.status_code == 401:
                speak("News API key is invalid")
                print("401 Error - Invalid API key")
            
            elif r.status_code == 429:
                speak("Too many requests. Try again later")
                print("429 Error - Rate limit exceeded")
            
            else:
                speak("Could not fetch news")
                print(f"HTTP Error: {r.status_code}")
        
        except requests.exceptions.Timeout:
            speak("Request timed out. Check internet connection")
            print("Timeout error")
        
        except requests.exceptions.ConnectionError:
            speak("No internet connection")
            print("Connection error")
        
        except Exception as e:
            speak("Sorry, error getting news")
            print(f"Error: {e}")
    
    elif c.lower().startswith("play"):
        song = c.lower().replace("play ", "").strip()
        print(f"Looking for song: '{song}'")
        
        if song in music_library.music:
            link = music_library.music[song]
            speak(f"Playing {song}")
            webbrowser.open(link)
            print(f"Playing: {song}")
        else:
            speak(f"Sorry, I couldn't find {song}")
            print(f"Song '{song}' not in library")
    
    else:
        speak("Sorry, I didn't understand that command")
        print(f"Unknown command: '{c}'")

if __name__ == "__main__":
    speak("Initializing Jarvis")
    print("\n" + "="*60)
    print("JARVIS VOICE ASSISTANT")
    print("="*60)
    
    speak("I can open websites, play music, and read news for you")
    print("Commands:")
    print("  - 'open google/linkedin/youtube'")
    print("  - 'news' (fetches headlines)")
    print("  - 'play [song name]' (from music library)")
    print("="*60 + "\n")
    
    speak("First, let me know your name")
    print("🎤 First, let me know your name...")
    user_name = get_user_name()
    
    speak(f"Ready to serve you, {user_name}!")
    print(f"\n✅ Ready to serve you, {user_name}!")
    
    while True:
        try:
            with sr.Microphone() as source:
                print("\n🎤 Listening for wake word 'Jarvis'...")
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = recognizer.listen(source, timeout=3, phrase_time_limit=2)
            
            word = recognizer.recognize_google(audio)
            print(f"👂 You said: '{word}'")
            
            if word.lower() == "jarvis":
                speak(f"How can I help you, {USER_NAME}?")
                print(f"✅ Jarvis activated! Ready to assist {USER_NAME}")
                
                with sr.Microphone() as source:
                    print("🎤 Speak your command now...")
                    recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
                
                command = recognizer.recognize_google(audio)
                print(f"📝 Command: '{command}'")
                
                processcommand(command)
        
        except sr.WaitTimeoutError:
            print("⏱️  Timeout (no speech)")
        
        except sr.UnknownValueError:
            print("❓ Couldn't understand (speak clearly)")
        
        except sr.RequestError as e:
            speak("Internet connection error")
            print(f"❌ Google API error: {e}")
        
        except KeyboardInterrupt:
            print(f"\n\n👋 Goodbye, {USER_NAME}!")
            speak(f"Goodbye, {USER_NAME}. Have a great day!")
            break
        
        except Exception as e:
            print(f"⚠️  Error: {e}")
            """Why this works:
Old code: Created engine ONCE at line 12, reused forever → error (stops working after first call)

New code: Creates FRESH engine for EVERY speak() call → WORKS (always fresh engine)"""

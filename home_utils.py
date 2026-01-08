# home_utils.py
import os
import io
import re
from typing import Optional, Dict

from dotenv import load_dotenv
import paho.mqtt.client as mqtt
import speech_recognition as sr
from pydub import AudioSegment

load_dotenv()

MQTT_BROKER = os.getenv("MQTT_BROKER", "127.0.0.1")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_USERNAME = os.getenv("MQTT_USERNAME", "")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD", "")
MQTT_TOPIC_BASE = os.getenv("MQTT_TOPIC_BASE", "home/voice_assistant")

# ------------------------
# MQTT client (simple)
# ------------------------
def get_mqtt_client() -> mqtt.Client:
    client = mqtt.Client()
    if MQTT_USERNAME:
        client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)
    client.connect(MQTT_BROKER, MQTT_PORT, 60)
    return client


def send_mqtt_command(location: str, device: str, action: str) -> None:
    """
    Publish a simple ON/OFF or similar command to an MQTT topic.
    Topic structure: {base}/{location}/{device}
    Payload: action (e.g., ON, OFF, BRIGHTER, DIMMER).
    """
    topic = f"{MQTT_TOPIC_BASE}/{location}/{device}"
    client = get_mqtt_client()
    client.publish(topic, action)
    client.disconnect()


# ------------------------
# Speech to text
# ------------------------
def audio_bytes_to_text(audio_bytes: bytes) -> Optional[str]:
    """
    Convert raw audio bytes from Streamlit's st.audio_input to text.
    Uses SpeechRecognition with Google Web Speech API for simplicity.
    """
    if not audio_bytes:
        return None

    # Streamlit gives raw bytes (WebM/OGG); use pydub to convert to WAV
    audio = AudioSegment.from_file(io.BytesIO(audio_bytes))
    wav_buffer = io.BytesIO()
    audio.export(wav_buffer, format="wav")
    wav_buffer.seek(0)

    recognizer = sr.Recognizer()
    with sr.AudioFile(wav_buffer) as source:
        audio_data = recognizer.record(source)

    try:
        text = recognizer.recognize_google(audio_data)
        return text
    except sr.UnknownValueError:
        return None
    except sr.RequestError as e:
        # No network or API error
        return None


# ------------------------
# Intent parsing
# ------------------------
def parse_command(text: str) -> Dict[str, Optional[str]]:
    """
    Very simple heuristic NLU: turn free text into device/location/action.
    Examples:
      - "turn on the living room light"
      - "switch off bedroom fan"
      - "dim the kitchen lights"
    """
    text_low = text.lower()

    # detect action
    action = None
    if any(p in text_low for p in ["turn on", "switch on", "lights on", "start"]):
        action = "ON"
    elif any(p in text_low for p in ["turn off", "switch off", "lights off", "stop"]):
        action = "OFF"
    elif "brighter" in text_low or "increase brightness" in text_low:
        action = "BRIGHTER"
    elif "dimmer" in text_low or "decrease brightness" in text_low:
        action = "DIMMER"

    # detect device
    device = None
    if "light" in text_low or "lights" in text_low:
        device = "light"
    elif "fan" in text_low:
        device = "fan"
    elif "ac" in text_low or "air conditioner" in text_low:
        device = "ac"
    elif "tv" in text_low or "television" in text_low:
        device = "tv"

    # detect location
    location = "default"
    for loc in ["living room", "bedroom", "kitchen", "hall", "office"]:
        if loc in text_low:
            location = loc.replace(" ", "_")
            break

    return {
        "raw": text,
        "action": action,
        "device": device,
        "location": location,
    }


def human_readable_response(intent: Dict[str, Optional[str]]) -> str:
    """
    Build a friendly confirmation string.
    """
    if not intent.get("action") or not intent.get("device"):
        return "I couldn't fully understand the device/action. Please repeat more clearly."

    loc = intent["location"].replace("_", " ") if intent.get("location") else "your home"
    act = intent["action"]
    dev = intent["device"]

    if act == "ON":
        phrase = "turning on"
    elif act == "OFF":
        phrase = "turning off"
    elif act == "BRIGHTER":
        phrase = "making brighter"
    elif act == "DIMMER":
        phrase = "making dimmer"
    else:
        phrase = f"setting {dev}"

    return f"Okay, {phrase} the {dev} in the {loc}."

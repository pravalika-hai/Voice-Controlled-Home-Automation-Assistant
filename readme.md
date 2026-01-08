```markdown
# Voice-Controlled Home Automation Assistant

## Setup and Execution Guide

This document describes the complete setup required to run the Voice-Controlled Home Automation Assistant on Windows. The steps cover environment creation, dependency installation, FFmpeg setup, MQTT configuration, and running the Streamlit application.

## 1. Project Directory

Place the project in any folder of your choice. Example:

```
C:\Projects\VoiceAssistant
```

Navigate to the project:

```powershell
cd C:\Projects\VoiceAssistant
```

## 2. Create and Activate a Virtual Environment

```powershell
python -m venv env
env\Scripts\activate
```

## 3. Install Dependencies

The project contains a `requirements.txt` file. Install all required packages with:

```powershell
pip install -r requirements.txt
```

This installs core dependencies such as:

- streamlit
- python-dotenv
- paho-mqtt
- SpeechRecognition
- pydub

## 4. Install FFmpeg

Install FFmpeg using WinGet:

```powershell
winget install --id=Gyan.FFmpeg --source=winget
```

## 5. Add FFmpeg to System PATH

After installation, locate the FFmpeg `bin` directory. It will be similar to:

```
C:\Users\<username>\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source\ffmpeg-8.0-full_build\bin
```

Add this directory to:

```
System Properties → Advanced → Environment Variables → User Variables → Path → New
```

Close and reopen PowerShell, then verify:

```powershell
ffmpeg -version
```

## 6. Create and Configure the .env File

Create a `.env` file in the project root:

```
MQTT_BROKER=127.0.0.1
MQTT_PORT=1883
MQTT_USERNAME=
MQTT_PASSWORD=
MQTT_TOPIC_BASE=home/voice_assistant
```

## 7. Start the MQTT Broker

Start Mosquitto using one of the following options.

**Option A: Run directly**

```powershell
mosquitto
```

**Option B: Start the Windows service**

```powershell
net start mosquitto
```

Mosquitto must remain running while the application is active.

## 8. Optional: Test MQTT

Create a test file named `test_mqtt.py`:

```python
import paho.mqtt.client as mqtt

client = mqtt.Client()
client.connect("127.0.0.1", 1883, 60)
client.publish("home/voice_assistant/test", "Test message")
client.disconnect()
```

Run:

```powershell
python test_mqtt.py
```

## 9. Run the Streamlit Application

Activate the virtual environment if needed:

```powershell
env\Scripts\activate
```

Run the project:

```powershell
streamlit run app.py
```

The application will open in a browser window.

## 10. Running the Project in Future Sessions

Use the following sequence:

```powershell
cd C:\Projects\VoiceAssistant
env\Scripts\activate
mosquitto
streamlit run app.py
```
```
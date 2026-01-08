# app.py
import streamlit as st

from home_utils import (
    audio_bytes_to_text,
    parse_command,
    send_mqtt_command,
    human_readable_response,
)

st.set_page_config(
    page_title="Voice-Controlled Home Assistant",
    page_icon="🎙️",
    layout="wide",
)

st.title("🎙️ Voice-Controlled Home Automation Assistant")

st.markdown(
    """
Use your **voice** to control smart devices via MQTT.  
This demo listens to a short command, converts it to text, parses the intent,
and sends a control message to your MQTT broker (e.g., Home Assistant, ESP32, or Raspberry Pi).
"""
)

with st.sidebar:
    st.header("Examples")
    st.markdown(
        """
Try saying:
- "Turn on the living room light"  
- "Switch off bedroom fan"  
- "Make the kitchen lights brighter"  
- "Turn off all lights in the hall"  
"""
    )
    st.markdown("---")
    st.info("Ensure your MQTT broker is running and topics are wired to your devices.")

st.markdown("---")

col_left, col_right = st.columns(2)

with col_left:
    st.subheader("1️⃣ Record your command")
    audio = st.audio_input("Press the mic icon and speak a short command")

    if audio is not None:
        st.success("Audio captured. Click 'Transcribe & Send' to process it.")

    transcribed_text = st.text_input(
        "Or type a command here (optional)",
        placeholder="e.g., Turn on the living room light",
    )

    if st.button("Transcribe & Send", type="primary"):
        text = transcribed_text.strip()

        # If no manual text and audio present, run STT
        if not text and audio is not None:
            with st.spinner("Converting your voice to text..."):
                text_from_audio = audio_bytes_to_text(audio.getvalue())
            if text_from_audio:
                text = text_from_audio
                st.success(f"Recognized: {text}")
            else:
                st.error("Could not recognize speech. Please try again or type the command.")
                text = ""

        if not text:
            st.warning("Please provide a voice or text command.")
        else:
            with st.spinner("Understanding your command..."):
                intent = parse_command(text)
            st.session_state["last_intent"] = intent

            with st.spinner("Sending MQTT command..."):
                if intent.get("action") and intent.get("device"):
                    send_mqtt_command(
                        location=intent["location"],
                        device=intent["device"],
                        action=intent["action"],
                    )
                    st.success("Command sent to MQTT.")
                else:
                    st.warning("Intent incomplete. No MQTT command sent.")

with col_right:
    st.subheader("2️⃣ Command understanding")
    intent = st.session_state.get("last_intent", None)

    if intent is None:
        st.info("After you send a command, its interpretation will appear here.")
    else:
        st.markdown(f"**Raw text:** `{intent['raw']}`")
        st.markdown(f"- Action: `{intent['action']}`")
        st.markdown(f"- Device: `{intent['device']}`")
        st.markdown(f"- Location: `{intent['location']}`")

        st.markdown("---")
        st.markdown("**Assistant reply:**")
        st.write(human_readable_response(intent))

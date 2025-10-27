from tkinter import *
from nltk.corpus import wordnet
import nltk
import speech_recognition as sr
from deep_translator import GoogleTranslator
from gtts import gTTS
from playsound import playsound
import os

# Download WordNet if needed
nltk.download('wordnet', quiet=True)
nltk.download('omw-1.4', quiet=True)

# --- Helper functions ---
def translate_text(text, src_lang, target_lang):
    try:
        return GoogleTranslator(source=src_lang, target=target_lang).translate(text)
    except:
        return f"Translation Error ({target_lang})"

def pronounce_text(text, lang_code):
    if not text.strip():
        return
    try:
        tts = gTTS(text=text, lang=lang_code)
        filename = "temp_audio.mp3"
        tts.save(filename)
        playsound(filename)
        os.remove(filename)
    except Exception as e:
        detected_label.config(text=f"Pronounce Error: {str(e)}")

def listen():
    """Voice input from microphone"""
    r = sr.Recognizer()
    with sr.Microphone() as source:
        detected_label.config(text="Listening...")
        root.update()
        r.adjust_for_ambient_noise(source)
        audio = r.listen(source)
    try:
        result = r.recognize_google(audio)
        text_entry.delete("1.0", END)
        text_entry.insert(END, result)
        detected_label.config(text=f"You said: {result}")
    except Exception as e:
        detected_label.config(text=f"Error recognizing speech: {str(e)}")

def get_synonyms_antonyms(word):
    synonyms = set()
    antonyms = set()
    for syn in wordnet.synsets(word):
        for l in syn.lemmas():
            synonyms.add(l.name().replace('_', ' '))
            if l.antonyms():
                antonyms.add(l.antonyms()[0].name().replace('_', ' '))
    return list(synonyms), list(antonyms)

def process_translation():
    text = text_entry.get("1.0", END).strip()
    if not text:
        detected_label.config(text="Please enter a word or sentence.")
        return

    # Clear previous outputs
    for box in [output_text, synonyms_box, antonyms_box]:
        box.config(state=NORMAL)
        box.delete("1.0", END)

    input_lang = lang_var.get()
    options = [o for o, var in zip(["Translate", "Similar Words", "Opposite Words"], option_vars) if var.get()]
    if not input_lang:
        detected_label.config(text="Please select input language.")
        return

    lang_code_map = {"English": "en", "Sinhala": "si", "Tamil": "ta"}
    src_code = lang_code_map[input_lang]

    # --- Translation ---
    if "Translate" in options:
        for code in ["en", "si", "ta"]:
            if code != src_code:
                lang_name = [k for k, v in lang_code_map.items() if v == code][0]
                translation = translate_text(text, src_code, code)
                output_text.insert(END, f"{lang_name}: {translation}\n")

    # --- Synonyms / Antonyms ---
    if "Similar Words" in options or "Opposite Words" in options:
        try:
            # Translate input to English if not already
            if src_code != 'en':
                text_en = translate_text(text, src_code, 'en')
            else:
                text_en = text

            syns_en, ants_en = get_synonyms_antonyms(text_en)

            # Translate synonyms/antonyms back to original language
            syns = [translate_text(w, 'en', src_code) for w in syns_en[:10]] if syns_en else []
            ants = [translate_text(w, 'en', src_code) for w in ants_en[:10]] if ants_en else []

        except:
            syns, ants = [], []

        if "Similar Words" in options:
            synonyms_box.insert(END, ", ".join(syns) if syns else "No synonyms found.")
        if "Opposite Words" in options:
            antonyms_box.insert(END, ", ".join(ants) if ants else "No antonyms found.")

    for box in [output_text, synonyms_box, antonyms_box]:
        box.config(state=DISABLED)

    detected_label.config(text=f"Processed for {input_lang}")

def pronounce_box_text(box, lang_code):
    text = box.get("1.0", END).strip()
    pronounce_text(text, lang_code)

# --- GUI ---
root = Tk()
root.title("Voice-Enabled Trilingual Translator")
root.geometry("800x750")
root.configure(bg="#f0f0f0")

# Input language selection
Label(root, text="Select Input Language:", font=("Arial", 12, "bold"), bg="#f0f0f0").pack(pady=5)
lang_var = StringVar()
frame_lang = Frame(root, bg="#f0f0f0")
frame_lang.pack(pady=5)
for lang in ["English", "Sinhala", "Tamil"]:
    Radiobutton(frame_lang, text=lang, variable=lang_var, value=lang, font=("Arial", 11), bg="#f0f0f0").pack(side=LEFT, padx=10)

# Text input
Label(root, text="Enter Word / Sentence:", font=("Arial", 12, "bold"), bg="#f0f0f0").pack(pady=5)
text_entry = Text(root, height=3, width=70)
text_entry.pack(pady=5)

# Buttons for voice input and process
frame_btn = Frame(root, bg="#f0f0f0")
frame_btn.pack(pady=10)
Button(frame_btn, text="Speak Input", command=listen, bg="#2196F3", fg="white", font=("Arial", 12, "bold")).grid(row=0, column=0, padx=10)
Button(frame_btn, text="Process", command=process_translation, bg="#4CAF50", fg="white", font=("Arial", 12, "bold")).grid(row=0, column=1, padx=10)

# Option checkboxes
Label(root, text="Select Options:", font=("Arial", 12, "bold"), bg="#f0f0f0").pack(pady=5)
option_vars = []
frame_options = Frame(root, bg="#f0f0f0")
frame_options.pack()
for option in ["Translate", "Similar Words", "Opposite Words"]:
    var = BooleanVar()
    Checkbutton(frame_options, text=option, variable=var, bg="#f0f0f0", font=("Arial", 11)).pack(side=LEFT, padx=10)
    option_vars.append(var)

detected_label = Label(root, text="", font=("Arial", 11, "italic"), fg="blue", bg="#f0f0f0")
detected_label.pack()

# Output boxes with pronounce buttons
def create_output_frame(title, box, lang_code):
    Label(root, text=title, font=("Arial", 12, "bold"), bg="#f0f0f0").pack()
    box.pack(pady=5)
    Button(root, text=f"Pronounce {title}", command=lambda b=box, l=lang_code: pronounce_box_text(b, l), bg="#FF9800", fg="white").pack(pady=2)

output_text = Text(root, height=4, width=70, state=DISABLED)
create_output_frame("Translations", output_text, 'en')  # default English pronunciation

synonyms_box = Text(root, height=4, width=70, state=DISABLED)
create_output_frame("Similar Words", synonyms_box, 'en')

antonyms_box = Text(root, height=4, width=70, state=DISABLED)
create_output_frame("Opposite Words", antonyms_box, 'en')

root.mainloop()

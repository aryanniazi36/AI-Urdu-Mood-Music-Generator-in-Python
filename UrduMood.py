import tkinter as tk
from tkinter import messagebox, scrolledtext
from textblob import TextBlob
from gtts import gTTS
import pyttsx3
import pygame
import os
import random
import csv
from datetime import datetime
import matplotlib.pyplot as plt

# ----------------- Initialize -----------------
engine = pyttsx3.init()
pygame.mixer.init()

SONG_FOLDER = "urdu_songs"
mood_songs = {
    "happy": ["happy1.mp3"],
    "sad": ["sad1.mp3"],
    "relaxed": ["relaxed1.mp3"]
}

CSV_FILE = "mood_history.csv"

# ----------------- Functions -----------------
def detect_mood():
    text = mood_entry.get()
    if not text.strip():
        messagebox.showwarning("Warning", "Please enter your mood text.")
        return

    # Basic Urdu keyword detection
    urdu_happy = ["خوش", "مزہ", "مسکرانا"]
    urdu_sad = ["اداس", "غم", "مایوس"]
    urdu_relaxed = ["آرام", "سکون", "پرسکون"]

    polarity = TextBlob(text).sentiment.polarity
    mood = "relaxed"  # default

    if any(word in text for word in urdu_happy) or polarity > 0.2:
        mood = "happy"
    elif any(word in text for word in urdu_sad) or polarity < -0.2:
        mood = "sad"
    elif any(word in text for word in urdu_relaxed):
        mood = "relaxed"

    speak_mood(mood)
    log_mood(text, mood)
    play_music(mood)

def speak_mood(mood):
    try:
        # Urdu TTS
        urdu_texts = {
            "happy": "آپ کا موڈ خوش ہے",
            "sad": "آپ کا موڈ اداس ہے",
            "relaxed": "آپ کا موڈ پرسکون ہے"
        }
        tts = gTTS(text=urdu_texts[mood], lang='ur')
        tts.save("mood.mp3")
        pygame.mixer.music.load("mood.mp3")
        pygame.mixer.music.play()
    except Exception as e:
        print("TTS Error:", e)

def play_music(mood):
    pygame.mixer.music.stop()
    songs = mood_songs[mood]
    song = random.choice(songs)
    song_path = os.path.join(SONG_FOLDER, song)

    if os.path.exists(song_path):
        pygame.mixer.music.load(song_path)
        pygame.mixer.music.play()
        status_label.config(text=f"Playing {mood} song: {song}")
    else:
        status_label.config(text=f"File not found: {song_path}")

def log_mood(text, mood):
    with open(CSV_FILE, "a", newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow([datetime.now().strftime("%Y-%m-%d %H:%M:%S"), text, mood])

def show_history():
    if not os.path.exists(CSV_FILE):
        messagebox.showinfo("Info", "No mood history yet.")
        return
    history_window = tk.Toplevel(root)
    history_window.title("Mood History")
    st = scrolledtext.ScrolledText(history_window, width=60, height=20)
    st.pack()
    with open(CSV_FILE, "r", encoding='utf-8') as file:
        st.insert(tk.END, file.read())

def plot_moods():
    if not os.path.exists(CSV_FILE):
        messagebox.showinfo("Info", "No mood history to plot.")
        return
    moods = {"happy":0, "sad":0, "relaxed":0}
    with open(CSV_FILE, "r", encoding='utf-8') as file:
        reader = csv.reader(file)
        for row in reader:
            moods[row[2]] += 1
    plt.bar(moods.keys(), moods.values(), color=['green','red','blue'])
    plt.title("Mood Distribution")
    plt.show()

# ----------------- GUI -----------------
root = tk.Tk()
root.title("AI Mood-based Urdu Music Generator")
root.geometry("500x350")

tk.Label(root, text="Apna mood type karein (Urdu/English):").pack(pady=10)
mood_entry = tk.Entry(root, width=50)
mood_entry.pack(pady=10)

tk.Button(root, text="Generate Music", command=detect_mood).pack(pady=5)
tk.Button(root, text="Show Mood History", command=show_history).pack(pady=5)
tk.Button(root, text="Plot Mood Distribution", command=plot_moods).pack(pady=5)

status_label = tk.Label(root, text="")
status_label.pack(pady=10)

root.mainloop()

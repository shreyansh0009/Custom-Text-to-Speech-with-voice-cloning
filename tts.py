from gtts import gTTS
from gtts.lang import tts_langs
import tkinter as tk
from tkinter import Label, Button, Entry, OptionMenu,  filedialog, messagebox
from googletrans import Translator
from TTS.api import TTS
import os
import pygame


os.makedirs("voices", exist_ok=True)
custom_voice_path = None


def upload_custom_voice():
    
    global custom_voice_path
    file_path = filedialog.askopenfilename(
        title="Select your voice sample",
        filetypes=[("WAV files", "*.wav")]
    )
    if file_path:
        custom_voice_path = file_path
        messagebox.showinfo("Voice Uploaded", f"Custom voice loaded:\n{file_path}")
    else:
        messagebox.showwarning("No File", "No voice file selected.")


def speak():
    text = entry.get()
    lang_code = lang_dict[language_var.get()]
    tld_code = tld_dict[accent_var.get()]
    target_lang = translate_lang.get().strip()
    voice_choice = voice_var.get()
    
    if target_lang and target_lang not in langs:
        print(f"Warning: '{target_lang}' not supported, using original language")
        target_lang = None

    if text:
        translated_text = text

        if target_lang:
            translator = Translator()
            try:
                translated_text = translator.translate(text, dest=target_lang).text
                print(f"Translated Text: {translated_text}")
            except Exception as e:
                print(f"Translation Error: {e}")

        try:
            
            filename = "output.wav" if voice_choice == "Custom" else "output.mp3"
            
            if voice_choice == "Default":
                tts = gTTS(text=translated_text, lang=target_lang or lang_code, tld=tld_code, slow=True)
                tts.save(filename)
                
            else:
                
                if not custom_voice_path:
                    messagebox.showerror("No Voice", "Please upload your voice sample first.")
                    return
                
                xtts_lang_map = {
                    'en': 'en',
                    'es': 'es',
                    'fr': 'fr',
                    'de': 'de',
                    'it': 'it',
                    'pt': 'pt',
                    'pl': 'pl',
                    'tr': 'tr',
                    'ru': 'ru',
                    'nl': 'nl',
                    'cs': 'cs',
                    'ar': 'ar',
                    'zh': 'zh-cn',
                    'zh-cn': 'zh-cn',
                    'ja': 'ja',
                    'hu': 'hu',
                    'ko': 'ko',
                    'hi': 'hi'
                }
                
                tts_lang = target_lang or lang_code
                mapped_lang = xtts_lang_map.get(tts_lang, 'en')
                
                if tts_lang not in xtts_lang_map:
                    messagebox.showwarning("Language Warning", f"Voice cloning only supports English, French, and Portuguese.\n'{tts_lang}' not supported. Using English instead.\n\nSupported codes: en, fr, pt")
                
                tts = TTS(model_name="tts_models/multilingual/multi-dataset/xtts_v2", progress_bar=True)
                speed = speed_var.get()
                tts.tts_to_file(
                    text=translated_text,
                    speaker_wav=custom_voice_path,
                    language=mapped_lang,
                    file_path=filename,
                    speed=speed
                )
                
            
            
            pygame.mixer.init()
            pygame.mixer.music.load(filename)
            pygame.mixer.music.play()
            
            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(10)
            os.remove(filename)
            
        except Exception as e:
            print(f"TTS Error: {e}")


def Exit():
    ui.destroy()


def Reset():
    Msg.set("")
    translate_lang.set("")



ui = tk.Tk()
ui.geometry('680x500')
ui.resizable(0, 0)
ui.config(bg='ghost white')
ui.title("Text to Speech (gTTS) + Translator")

Label(ui, text='TEXT TO SPEECH + TRANSLATOR', font='arial 20 bold', bg='white smoke').pack(pady=10)
Label(ui, text='Enter Text', font='arial 15 bold', bg='white smoke').place(x=20, y=70)

Msg = tk.StringVar()
entry = tk.Entry(ui, textvariable=Msg, width=60)
entry.place(x=20, y=110)


Label(ui, text='Select Input Language', font='arial 15 bold', bg='white smoke').place(x=20, y=150)
langs = tts_langs()
lang_dict = {v: k for k, v in langs.items()}
language_var = tk.StringVar(ui)
language_var.set('English')
language_menu = OptionMenu(ui, language_var, *lang_dict.keys())
language_menu.config(width=15, font=('arial', 10))
language_menu.place(x=300, y=150)


Label(ui, text='Select Accent', font='arial 15 bold', bg='white smoke').place(x=20, y=190)
tld_dict = {
    'US': 'com',
    'UK': 'co.uk',
    'India': 'co.in',
    'Australia': 'com.au'
}
accent_var = tk.StringVar(ui)
accent_var.set('US')
accent_menu = OptionMenu(ui, accent_var, *tld_dict.keys())
accent_menu.config(width=15, font=('arial', 10))
accent_menu.place(x=300, y=190)


Label(ui, text='Translate to', font='arial 15 bold', bg='white smoke').place(x=20, y=230)
translate_lang = tk.StringVar()
Entry(ui, textvariable=translate_lang, width=10, font=('arial', 14)).place(x=330, y=235)


Label(ui, text='Voice Type', font='arial 15 bold', bg='white smoke').place(x=20, y=275)
voice_var = tk.StringVar(ui)
voice_var.set('Default')
voice_menu = OptionMenu(ui, voice_var, 'Default', 'Custom')
voice_menu.config(width=15, font=('arial', 10))
voice_menu.place(x=300, y=275)

Button(ui, text="Upload Voice", font='arial 12', command=upload_custom_voice, bg='lightblue').place(x=500, y=275)


Label(ui, text='Voice Speed', font='arial 15 bold', bg='white smoke').place(x=20, y=315)
speed_var = tk.DoubleVar(ui)
speed_var.set(1.0)
speed_menu = OptionMenu(ui, speed_var, 0.6, 0.8, 1.0, 1.2, 1.4)
speed_menu.config(width=15, font=('arial', 10))
speed_menu.place(x=300, y=315)



Button(ui, text="SPEAK", font='arial 15 bold', command=speak, width=6).place(x=40, y=380)
Button(ui, text='RESET', font='arial 15 bold', command=Reset, bg='lightgrey').place(x=180, y=380)
Button(ui, text='EXIT', font='arial 15 bold', command=Exit, bg='OrangeRed1').place(x=320, y=380)

ui.mainloop()

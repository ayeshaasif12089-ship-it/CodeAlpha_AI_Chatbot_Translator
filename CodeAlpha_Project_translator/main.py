import customtkinter as ctk
import threading
from googletrans import Translator, LANGUAGES
from gtts import gTTS
import pygame
import pyperclip
import uuid
import os

# --- Configuration ---
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("dark-blue")

class ProTranslatorApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window Setup
        self.title("CodeAlpha Ultimate Translator")
        self.geometry("950x650")
        
        # Data & Tools
        self.translator = Translator()
        pygame.mixer.init()
        self.history_list = [] # Store past translations

        # Layout
        self.create_layout()

    def create_layout(self):
        # --- TAB SYSTEM (High Impact Feature) ---
        self.tabview = ctk.CTkTabview(self, width=900, height=600)
        self.tabview.pack(padx=20, pady=20, fill="both", expand=True)

        self.tab_translate = self.tabview.add("Translate")
        self.tab_history = self.tabview.add("History")

        self.setup_translation_tab()
        self.setup_history_tab()

    def setup_translation_tab(self):
        # --- Header ---
        self.header_label = ctk.CTkLabel(
            self.tab_translate, 
            text="✨ AI Neural Translator", 
            font=("Roboto Medium", 26, "bold"),
            text_color="#3B8ED0"
        )
        self.header_label.pack(pady=(10, 20))

        # --- Language Controls ---
        self.controls_frame = ctk.CTkFrame(self.tab_translate, fg_color="transparent")
        self.controls_frame.pack(fill="x", padx=20)

        # Source Combo
        self.combo_src = ctk.CTkComboBox(self.controls_frame, values=self.get_language_list(), width=220)
        self.combo_src.set("English")
        self.combo_src.pack(side="left")

        # Swap Button (Icon)
        self.btn_swap = ctk.CTkButton(
            self.controls_frame, 
            text="⇄", 
            width=40, 
            font=("Arial", 20),
            fg_color="#444", 
            command=self.swap_languages
        )
        self.btn_swap.pack(side="left", padx=15)

        # Target Combo
        self.combo_tgt = ctk.CTkComboBox(self.controls_frame, values=self.get_language_list(), width=220)
        self.combo_tgt.set("Spanish")
        self.combo_tgt.pack(side="left")

        # Translate Button
        self.btn_translate = ctk.CTkButton(
            self.controls_frame, 
            text="TRANSLATE ⚡", 
            font=("Roboto", 14, "bold"),
            width=150,
            command=self.start_translation_thread
        )
        self.btn_translate.pack(side="right")

        # --- Text Areas ---
        self.text_area_frame = ctk.CTkFrame(self.tab_translate, fg_color="transparent")
        self.text_area_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Input
        self.input_box = ctk.CTkTextbox(self.text_area_frame, font=("Arial", 16), border_width=2)
        self.input_box.pack(side="left", fill="both", expand=True, padx=(0, 10))

        # Output
        self.output_box = ctk.CTkTextbox(self.text_area_frame, font=("Arial", 16), fg_color="#1E1E1E")
        self.output_box.pack(side="right", fill="both", expand=True, padx=(10, 0))
        self.output_box.configure(state="disabled")

        # --- Bottom Tools ---
        self.tools_frame = ctk.CTkFrame(self.tab_translate, fg_color="transparent")
        self.tools_frame.pack(fill="x", padx=20, pady=10)

        self.btn_clear = ctk.CTkButton(self.tools_frame, text="🗑 Clear", fg_color="#D32F2F", width=100, command=self.clear_text)
        self.btn_clear.pack(side="left")

        self.btn_speak = ctk.CTkButton(self.tools_frame, text="🔊 Listen", fg_color="#E67E22", width=100, command=self.start_speak_thread)
        self.btn_speak.pack(side="right", padx=10)

        self.btn_copy = ctk.CTkButton(self.tools_frame, text="📋 Copy", fg_color="#27AE60", width=100, command=self.copy_text)
        self.btn_copy.pack(side="right")

        self.status_label = ctk.CTkLabel(self.tab_translate, text="Ready", anchor="w")
        self.status_label.pack(side="bottom", fill="x", padx=20)

    def setup_history_tab(self):
        self.history_box = ctk.CTkTextbox(self.tab_history, font=("Consolas", 14), state="disabled")
        self.history_box.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.btn_clear_history = ctk.CTkButton(self.tab_history, text="Clear History", fg_color="#D32F2F", command=self.clear_history)
        self.btn_clear_history.pack(pady=10)

    # --- Utilities ---
    def get_language_list(self):
        return [lang.title() for lang in LANGUAGES.values()]

    def get_lang_code(self, lang_name):
        for code, name in LANGUAGES.items():
            if name == lang_name.lower():
                return code
        return "en"

    def swap_languages(self):
        src = self.combo_src.get()
        tgt = self.combo_tgt.get()
        self.combo_src.set(tgt)
        self.combo_tgt.set(src)

    def clear_text(self):
        self.input_box.delete("0.0", "end")
        self.output_box.configure(state="normal")
        self.output_box.delete("0.0", "end")
        self.output_box.configure(state="disabled")
        self.status_label.configure(text="Cleared.")

    # --- Logic ---
    def start_translation_thread(self):
        self.status_label.configure(text="Translating...")
        threading.Thread(target=self.perform_translation).start()

    def perform_translation(self):
        text = self.input_box.get("0.0", "end").strip()
        if not text:
            self.status_label.configure(text="Please enter text.")
            return

        src_code = self.get_lang_code(self.combo_src.get())
        dest_code = self.get_lang_code(self.combo_tgt.get())

        try:
            result = self.translator.translate(text, src=src_code, dest=dest_code)
            translated_text = result.text

            # Update Output
            self.output_box.configure(state="normal")
            self.output_box.delete("0.0", "end")
            self.output_box.insert("0.0", translated_text)
            self.output_box.configure(state="disabled")
            
            # Update History
            log = f"[{src_code} -> {dest_code}]: {text} = {translated_text}\n" + "-"*40 + "\n"
            self.update_history(log)

            self.status_label.configure(text="Done.")
        except Exception as e:
            self.status_label.configure(text="Connection Error.")
            print(e)

    def update_history(self, log):
        self.history_box.configure(state="normal")
        self.history_box.insert("0.0", log)
        self.history_box.configure(state="disabled")

    def clear_history(self):
        self.history_box.configure(state="normal")
        self.history_box.delete("0.0", "end")
        self.history_box.configure(state="disabled")

    def copy_text(self):
        text = self.output_box.get("0.0", "end").strip()
        if text:
            pyperclip.copy(text)
            self.status_label.configure(text="Copied!")

    # --- Audio Logic (Fixed) ---
    def start_speak_thread(self):
        threading.Thread(target=self.speak).start()

    def speak(self):
        text = self.output_box.get("0.0", "end").strip()
        if not text:
            return

        self.status_label.configure(text="Generating Audio...")
        try:
            dest_code = self.get_lang_code(self.combo_tgt.get())
            tts = gTTS(text=text, lang=dest_code)
            
            # Generate UNIQUE filename to prevent "File in use" errors
            filename = f"voice_{uuid.uuid4().hex}.mp3"
            tts.save(filename)

            pygame.mixer.music.load(filename)
            pygame.mixer.music.play()

            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(10)

            # Note: We cannot easily delete the file immediately in Windows while pygame is using it.
            # In a real app, we would clean up these files on app close.
            self.status_label.configure(text="Playing...")
        except Exception as e:
            self.status_label.configure(text="Audio not available for this language.")
            print(e)

if __name__ == "__main__":
    app = ProTranslatorApp()
    app.mainloop()
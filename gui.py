import io
import sys

import customtkinter as ctk
from tkinter import simpledialog

from lexer import tokenize
from my_interpreter import Interpreter, InterpreterError
from my_parser import Parser, ParserError
from voice_service import (
    apply_voice_code_mapping,
    listen_from_microphone,
    run_in_thread,
    speak_text,
    speech_to_text_available,
    text_to_speech_available,
)

# ---------------------------------------------------------------------------
# Theme
# ---------------------------------------------------------------------------
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

C = {
    "bg":           "#0f1419",
    "panel":        "#1a2332",
    "accent":       "#3b82f6",
    "accent_hover": "#2563eb",
    "success":      "#22c55e",
    "warning":      "#f59e0b",
    "danger":       "#ef4444",
    "muted":        "#94a3b8",
    "code_bg":      "#0d1117",
    "output_bg":    "#161b22",
    "dialog_bg":    "#1e293b",
}

SAMPLE_CODE = """\
fn greet(name) {
    print name;
}

let x = 10;
let y = 20;
let sum = x + y;
print sum;

greet("Hello");

let count = 3;
while (count > 0) {
    print count;
    count = count - 1;
}

if (sum > 25) {
    print sum;
} else {
    print 0;
}
"""

# ---------------------------------------------------------------------------
# Voice Input Dialog
# ---------------------------------------------------------------------------

class VoiceInputDialog(ctk.CTkToplevel):
    """
    A popup that:
      1. Shows a countdown while recording.
      2. Displays the recognized text for the user to review / edit.
      3. Returns the final text on Insert, or None on Cancel.
    """

    RECORD_SECS = 5

    def __init__(self, parent):
        super().__init__(parent)
        self.title("Voice Input")
        self.geometry("480x320")
        self.resizable(False, False)
        self.configure(fg_color=C["dialog_bg"])
        self.grab_set()          # modal
        self.lift()
        self.focus_force()

        self.result: str | None = None
        self._countdown_job = None
        self._remaining = self.RECORD_SECS

        self._build()
        self._start_recording()

    def _build(self):
        ctk.CTkLabel(
            self,
            text="🎤  Voice to Code",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#e2e8f0",
        ).pack(pady=(20, 4))

        self.status_lbl = ctk.CTkLabel(
            self,
            text="Preparing microphone…",
            font=ctk.CTkFont(size=13),
            text_color=C["warning"],
        )
        self.status_lbl.pack(pady=(0, 8))

        self.countdown_lbl = ctk.CTkLabel(
            self,
            text="",
            font=ctk.CTkFont(size=36, weight="bold"),
            text_color=C["accent"],
        )
        self.countdown_lbl.pack()

        ctk.CTkLabel(
            self,
            text="Recognized text (edit if needed):",
            font=ctk.CTkFont(size=12),
            text_color=C["muted"],
        ).pack(pady=(12, 2))

        self.text_box = ctk.CTkTextbox(
            self,
            height=70,
            font=ctk.CTkFont(family="Consolas", size=13),
            fg_color=C["code_bg"],
            text_color="#c9d1d9",
            border_width=1,
            border_color="#30363d",
            state="disabled",
        )
        self.text_box.pack(fill="x", padx=20)

        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=14)

        self.insert_btn = ctk.CTkButton(
            btn_frame,
            text="✔  Insert into Editor",
            width=170,
            fg_color=C["success"],
            hover_color="#16a34a",
            state="disabled",
            command=self._on_insert,
        )
        self.insert_btn.pack(side="left", padx=8)

        ctk.CTkButton(
            btn_frame,
            text="✖  Cancel",
            width=100,
            fg_color=C["danger"],
            hover_color="#b91c1c",
            command=self._on_cancel,
        ).pack(side="left", padx=8)

    # ------------------------------------------------------------------

    def _start_recording(self):
        self.status_lbl.configure(text=f"Recording… speak now  ({self.RECORD_SECS}s)", text_color=C["warning"])
        self.countdown_lbl.configure(text=str(self._remaining))
        self._tick()

        run_in_thread(
            target=lambda: listen_from_microphone(duration=self.RECORD_SECS),
            on_done=self._on_recognized,
            on_error=self._on_error,
        )

    def _tick(self):
        if self._remaining > 0:
            self.countdown_lbl.configure(text=str(self._remaining))
            self._remaining -= 1
            self._countdown_job = self.after(1000, self._tick)
        else:
            self.countdown_lbl.configure(text="⏳ Processing…")
            self.status_lbl.configure(text="Transcribing speech…", text_color=C["accent"])

    def _on_recognized(self, raw_text: str):
        if self._countdown_job:
            self.after_cancel(self._countdown_job)
        mapped = apply_voice_code_mapping(raw_text)
        self.after(0, lambda: self._show_result(raw_text, mapped))

    def _show_result(self, raw: str, mapped: str):
        self.countdown_lbl.configure(text="✓")
        self.status_lbl.configure(
            text=f'Heard: "{raw}"',
            text_color=C["success"],
        )
        self.text_box.configure(state="normal")
        self.text_box.delete("1.0", "end")
        self.text_box.insert("1.0", mapped)
        self.insert_btn.configure(state="normal")

    def _on_error(self, exc: Exception):
        if self._countdown_job:
            self.after_cancel(self._countdown_job)
        msg = str(exc)
        if "internet" in msg.lower() or "connection" in msg.lower() or "recognize" in msg.lower():
            friendly = "Could not understand speech.\nCheck internet & try speaking clearly."
        elif "sounddevice" in msg.lower() or "PortAudio" in msg:
            friendly = "Microphone not found.\nCheck mic connection & Windows mic permissions."
        else:
            friendly = f"Voice error:\n{msg}"
        self.after(0, lambda: self._show_error(friendly))

    def _show_error(self, msg: str):
        self.countdown_lbl.configure(text="✗")
        self.status_lbl.configure(text=msg, text_color=C["danger"])
        self.text_box.configure(state="normal")
        self.text_box.insert("1.0", "— no text —")

    def _on_insert(self):
        self.result = self.text_box.get("1.0", "end").strip()
        self.destroy()

    def _on_cancel(self):
        self.result = None
        self.destroy()


# ---------------------------------------------------------------------------
# Main application window
# ---------------------------------------------------------------------------

class CompilerGUI(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Mini Compiler Studio")
        self.geometry("1100x720")
        self.minsize(900, 600)
        self.configure(fg_color=C["bg"])

        self._voice_busy = False
        self._build_ui()
        self._load_sample()
        self._refresh_status_bar()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _build_ui(self):
        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(20, 4))

        ctk.CTkLabel(
            header,
            text="Mini Compiler Studio",
            font=ctk.CTkFont(family="Segoe UI", size=26, weight="bold"),
            text_color="#e2e8f0",
        ).pack(side="left")

        ctk.CTkLabel(
            header,
            text="  Lexer  →  Parser  →  AST  →  Interpreter",
            font=ctk.CTkFont(size=12),
            text_color=C["muted"],
        ).pack(side="left", pady=(6, 0))

        # Toolbar
        toolbar = ctk.CTkFrame(self, fg_color=C["panel"], corner_radius=12)
        toolbar.pack(fill="x", padx=24, pady=6)

        # Run
        self.run_btn = ctk.CTkButton(
            toolbar, text="▶  Run", width=100, height=36,
            fg_color=C["success"], hover_color="#16a34a",
            command=self.run_code,
        )
        self.run_btn.pack(side="left", padx=(12, 4), pady=10)

        # Clear
        ctk.CTkButton(
            toolbar, text="Clear", width=76, height=36,
            fg_color="#334155", hover_color="#475569",
            command=self.clear_all,
        ).pack(side="left", padx=4, pady=10)

        # Sample
        ctk.CTkButton(
            toolbar, text="Sample", width=84, height=36,
            fg_color="#334155", hover_color="#475569",
            command=self._load_sample,
        ).pack(side="left", padx=4, pady=10)

        # Divider
        ctk.CTkFrame(toolbar, width=2, height=26, fg_color="#334155").pack(
            side="left", padx=10, pady=14)

        # Voice → Code
        self.voice_in_btn = ctk.CTkButton(
            toolbar, text="🎤  Voice → Code", width=150, height=36,
            fg_color=C["accent"], hover_color=C["accent_hover"],
            command=self.start_voice_input,
        )
        self.voice_in_btn.pack(side="left", padx=4, pady=10)

        # Read Code
        self.speak_code_btn = ctk.CTkButton(
            toolbar, text="🔊  Read Code", width=120, height=36,
            fg_color="#7c3aed", hover_color="#6d28d9",
            command=self.speak_editor_text,
        )
        self.speak_code_btn.pack(side="left", padx=4, pady=10)

        # Read Output
        self.speak_out_btn = ctk.CTkButton(
            toolbar, text="🔊  Read Output", width=130, height=36,
            fg_color="#7c3aed", hover_color="#6d28d9",
            command=self.speak_output_text,
        )
        self.speak_out_btn.pack(side="left", padx=4, pady=10)

        # Status label (right side)
        self.status_lbl = ctk.CTkLabel(
            toolbar, text="", font=ctk.CTkFont(size=12), text_color=C["muted"]
        )
        self.status_lbl.pack(side="right", padx=16)

        # --- Editor + Output ---
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=24, pady=6)
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(1, weight=3)
        content.grid_rowconfigure(3, weight=2)

        ctk.CTkLabel(
            content, text="Source Code",
            font=ctk.CTkFont(size=14, weight="bold"), anchor="w",
        ).grid(row=0, column=0, sticky="w", pady=(0, 4))

        self.code_input = ctk.CTkTextbox(
            content,
            font=ctk.CTkFont(family="Consolas", size=14),
            fg_color=C["code_bg"], text_color="#c9d1d9",
            border_color="#30363d", border_width=1, corner_radius=10,
            wrap="none",
        )
        self.code_input.grid(row=1, column=0, sticky="nsew")

        ctk.CTkLabel(
            content, text="Output / Errors",
            font=ctk.CTkFont(size=14, weight="bold"), anchor="w",
        ).grid(row=2, column=0, sticky="w", pady=(12, 4))

        self.output_box = ctk.CTkTextbox(
            content,
            font=ctk.CTkFont(family="Consolas", size=13),
            fg_color=C["output_bg"], text_color="#7ee787",
            border_color="#30363d", border_width=1, corner_radius=10,
            state="disabled",
        )
        self.output_box.grid(row=3, column=0, sticky="nsew")

        # Footer
        ctk.CTkLabel(
            self,
            text='Voice tip: say  "let x equals 10 semicolon"  →  inserts  let x = 10;',
            font=ctk.CTkFont(size=11), text_color=C["muted"],
        ).pack(pady=(2, 12))

    # ------------------------------------------------------------------
    # Status bar
    # ------------------------------------------------------------------

    def _refresh_status_bar(self):
        stt = "✓ mic ready" if speech_to_text_available() else "✗ mic (pip install sounddevice scipy SpeechRecognition)"
        tts = "✓ tts ready" if text_to_speech_available() else "✗ tts (pip install pyttsx3)"
        self.status_lbl.configure(text=f"{stt}   |   {tts}", text_color=C["muted"])

    def _set_status(self, msg: str, color: str | None = None):
        self.status_lbl.configure(text=msg, text_color=color or C["muted"])

    def _set_voice_busy(self, busy: bool):
        self._voice_busy = busy
        s = "disabled" if busy else "normal"
        self.voice_in_btn.configure(state=s)
        self.speak_code_btn.configure(state=s)
        self.speak_out_btn.configure(state=s)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _load_sample(self):
        self.code_input.delete("1.0", "end")
        self.code_input.insert("1.0", SAMPLE_CODE.strip() + "\n")

    def clear_all(self):
        self.code_input.delete("1.0", "end")
        self._set_output("")

    def _set_output(self, text: str):
        self.output_box.configure(state="normal")
        self.output_box.delete("1.0", "end")
        self.output_box.insert("1.0", text)
        self.output_box.configure(state="disabled")

    # ------------------------------------------------------------------
    # Run code
    # ------------------------------------------------------------------

    def run_code(self):
        code = self.code_input.get("1.0", "end")
        self._set_output("")
        self.run_btn.configure(state="disabled")
        self._set_status("Running…", C["accent"])

        try:
            tokens = tokenize(code)
            tree = Parser(tokens).parse()
            interp = Interpreter()

            old_stdout, sys.stdout = sys.stdout, io.StringIO()
            try:
                interp.eval(tree)
                output = sys.stdout.getvalue()
            finally:
                sys.stdout = old_stdout

            self._set_output(output or "(no output)")
            self._set_status("Run completed ✓", C["success"])

        except (ParserError, InterpreterError) as e:
            self._set_output(str(e))
            self._set_status("Error", C["danger"])
        except Exception as e:
            self._set_output(f"Unexpected error: {e}")
            self._set_status("Error", C["danger"])
        finally:
            self.run_btn.configure(state="normal")

    # ------------------------------------------------------------------
    # Voice input  (opens VoiceInputDialog)
    # ------------------------------------------------------------------

    def start_voice_input(self):
        if self._voice_busy:
            return
        if not speech_to_text_available():
            self._set_output(
                "Voice input not available.\n\n"
                "Install required packages:\n"
                "  pip install sounddevice scipy SpeechRecognition\n\n"
                "Then restart the app."
            )
            return

        dialog = VoiceInputDialog(self)
        self.wait_window(dialog)          # block until dialog closes

        text = dialog.result
        if text:
            cursor = self.code_input.index("insert")
            self.code_input.insert(cursor, text + " ")
            self._set_status(
                f"Inserted: {text[:50]}{'…' if len(text) > 50 else ''}",
                C["success"],
            )

    # ------------------------------------------------------------------
    # Text-to-speech
    # ------------------------------------------------------------------

    def speak_editor_text(self):
        self._speak(self.code_input.get("1.0", "end").strip(), "No code to read.")

    def speak_output_text(self):
        self.output_box.configure(state="normal")
        text = self.output_box.get("1.0", "end").strip()
        self.output_box.configure(state="disabled")
        self._speak(text, "No output to read.")

    def _speak(self, text: str, empty_msg: str):
        if self._voice_busy:
            return
        if not text_to_speech_available():
            self._set_output("TTS not available. Run:  pip install pyttsx3")
            return
        if not text:
            self._set_status(empty_msg, C["warning"])
            return

        self._set_voice_busy(True)
        self._set_status("Speaking…", C["accent"])

        run_in_thread(
            lambda: speak_text(text),
            on_done=lambda _: self.after(0, self._speak_done),
            on_error=lambda e: self.after(0, lambda: self._speak_err(e)),
        )

    def _speak_done(self):
        self._set_voice_busy(False)
        self._set_status("Done speaking ✓", C["success"])

    def _speak_err(self, exc: Exception):
        self._set_voice_busy(False)
        self._set_status(f"TTS error: {exc}", C["danger"])


# ---------------------------------------------------------------------------

if __name__ == "__main__":
    app = CompilerGUI()
    app.mainloop()

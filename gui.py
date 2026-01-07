import tkinter as tk
from tkinter import ttk
import time
import requests
from random import randint

class App(tk.Tk):
    """Main application window."""
    def __init__(self):
        super().__init__()
        self.title("Typester")
        self.geometry('600x400')
        self.sample_widget = tk.Text(master=self, width=80, height=20)
        self.SAMPLE_TEXT = self.get_paragraph()
        self.sample_widget.insert(tk.END, self.SAMPLE_TEXT)
        self.sample_widget.pack()
        self.entry = tk.Entry(master=self)
        self.entry.bind('<Key>', self.check_char)
        self.entry.bind('<BackSpace>', self.decrement_index)
        self.entry.bind('<Left>', self.decrement_index)
        self.entry.bind('<Right>', self.increment_index)
        self.entry.bind('<Shift>', None)
        self.entry.pack(anchor=tk.CENTER)
        frame = tk.Frame(master=self, height=10).pack(fill=tk.X, pady=5)
        tk.Button(master=frame, text="Quit", command=self.destroy).pack(side=tk.RIGHT, padx=5)
        tk.Button(master=frame, text="Reset", command=self.reset).pack(side=tk.RIGHT, padx=5)
        self.sample_widget.tag_config('correct', background='green', foreground='black')
        self.sample_widget.tag_config('incorrect', background='red', foreground='black')

        self.index = 0
        self.correct_count = 0
        self.start_time = None

        self.wpm_var = tk.StringVar()
        tk.Label(master=frame, textvariable=self.wpm_var).pack(side=tk.LEFT, padx=5)
        
    def check_char(self, event):
        if self.start_time is None:
            self.start_time = time.time()
            self.update_wpm()
        if event.keysym in ("Shift_L", "Shift_R", "Control_L", "Control_R", "Alt_L", "Alt_R"):
            return
        print(f"current index: {self.index}, char: {event.char}, text: {self.SAMPLE_TEXT[self.index]}")
        if event.char == self.SAMPLE_TEXT[self.index]:
            self.sample_widget.tag_add('correct', f'1.{self.index}', f'1.{self.index + 1}')
            self.correct_count += 1
        else:
            self.sample_widget.tag_add('incorrect', f'1.{self.index}', f'1.{self.index + 1}')
        self.increment_index(event)

    def increment_index(self, event):
        if self.index == len(self.SAMPLE_TEXT) - 1:
            self.after_cancel(self.wpm_refresh)
        elif self.index < len(self.SAMPLE_TEXT) - 1:
            self.index += 1
        
    def decrement_index(self, event):
        if self.index > 0:
            self.index -= 1
            self.clear_tags(self.index)

    def clear_tags(self, index):
        self.sample_widget.tag_remove('correct', f'1.{index}', f'1.{index + 1}')
        self.sample_widget.tag_remove('incorrect', f'1.{index}', f'1.{index + 1}')
    
    def clear_all_tags(self):
        for i in range(len(self.SAMPLE_TEXT)):
            self.clear_tags(i)

    def update_wpm(self):
        elapsed_time = time.time() - self.start_time
        wpm = (self.correct_count / 5) / (elapsed_time / 60)
        self.wpm_var.set(f"WPM: {wpm:.2f}")
        self.wpm_refresh = self.after(1000, self.update_wpm)

    def reset(self):
        self.index = 0
        self.correct_count = 0
        self.start_time = None
        self.wpm_var.set("WPM: 0.00")
        self.clear_all_tags()
        self.entry.delete(0, tk.END)
        self.sample_widget.delete(1.0, tk.END)
        self.sample_widget.insert(1.0, self.get_paragraph())

    def get_paragraph(self):
        """
        Get a random paragraph from randomwordgenerator.com.
        """
        res = requests.get("https://randomwordgenerator.com/json/paragraphs.json").json()
        return res["data"][randint(0, len(res["data"]) - 1)]["paragraph"]
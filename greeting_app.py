"""
Auto-generated application: Greeting Generator

A simple app that generates a personalised greeting based on name and age.

Version: 1.0
"""

import tkinter as tk
from tkinter import ttk, messagebox

# --- Data field storage ---
# Maps field name -> tkinter StringVar (created after root window exists)
_data_vars: dict[str, tk.StringVar] = {}


def _get_field(name: str) -> str:
    """Read the current value of a data field."""
    var = _data_vars.get(name)
    return var.get() if var else ''


def _set_field(name: str, value) -> None:
    """Write a value into a data field."""
    var = _data_vars.get(name)
    if var:
        var.set(str(value))

# --- Application logic ---

# Pseudocode helpers
def _input(field_name: str) -> str:
    return _get_field(field_name)

def _output(field_name: str, value) -> None:
    _set_field(field_name, value)


def generate_greeting():
    """Auto-generated from pseudocode."""
    name = _input("username")
    age = _input("age")
    age = int(age)
    if age < 18:
        greeting = "Hello, young " + name + "!"
    elif age > 65:
        greeting = "Hello, dear " + name + "! Respect!"
    else:
        greeting = "Hello, " + name + "! You are " + str(age) + " years old."
    _output("greeting", greeting)

# --- UI construction ---


def build_ui(root: tk.Tk) -> None:
    """Build the application UI."""
    root.title('Greeting Generator')
    root.geometry('450x300')
    root.minsize(400, 300)

    # Create data-field variables
    _data_vars['username'] = tk.StringVar(value='')
    _data_vars['age'] = tk.StringVar(value='')
    _data_vars['greeting'] = tk.StringVar(value='')

    main_frame = ttk.Frame(root, padding=10)
    main_frame.pack(fill='both', expand=True)

    frame_user_info = ttk.LabelFrame(main_frame, text='User Info', padding=8)
    frame_user_info.pack(fill='x', padx=5, pady=5)
    ttk.Label(frame_user_info, text='Enter your name:').grid(row=0, column=0, columnspan=2, sticky='w', pady=2)
    entry_username = ttk.Entry(frame_user_info, textvariable=_data_vars['username'], width=40)
    entry_username.grid(row=1, column=0, columnspan=2, sticky='ew', pady=2)
    entry_username.insert(0, 'Your name')
    ttk.Label(frame_user_info, text='Enter your age:').grid(row=2, column=0, columnspan=2, sticky='w', pady=2)
    spin_age = ttk.Spinbox(frame_user_info, textvariable=_data_vars['age'], from_=0, to=150, width=15)
    spin_age.grid(row=3, column=0, columnspan=2, sticky='w', pady=2)
    ttk.Button(frame_user_info, text='Generate Greeting', command=generate_greeting).grid(row=4, column=0, columnspan=2, pady=6)
    out_greeting = ttk.Label(frame_user_info, textvariable=_data_vars['greeting'], relief='sunken', anchor='w', padding=4)
    out_greeting.grid(row=5, column=0, columnspan=2, sticky='ew', pady=2)


# --- Entry point ---

if __name__ == '__main__':
    root = tk.Tk()
    build_ui(root)
    root.mainloop()

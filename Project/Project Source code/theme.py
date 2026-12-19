"""Look and feel of the LifeLink window: colours, fonts, ttk styles and a few reusable widgets."""

import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk

# Dictionary of every colour used in the interface, so the look can be changed in one place.
COLORS = {
    "primary": "#C62828", "primary_dark": "#8E1B1B", "primary_soft": "#FDECEC",
    "bg": "#F3F4F8", "card": "#FFFFFF", "border": "#E1E4EB", "text": "#1F2937", "muted": "#6B7280",
    "heading": "#2B2F3A", "select": "#FAD4D4",
    "green": "#166534", "green_bg": "#EAF7EE",
    "amber": "#8A4B00", "amber_bg": "#FFF5E3",
    "red": "#9B1C1C", "red_bg": "#FDEEEE",
    "bar_total": "#CBD3E1",
}

FONT = "Segoe UI"
FONTS = {
    "base": (FONT, 10), "bold": (FONT, 10, "bold"), "small": (FONT, 9), "small_bold": (FONT, 9, "bold"),
    "title": (FONT, 18, "bold"), "h2": (FONT, 14, "bold"), "h3": (FONT, 11, "bold"), "kpi": (FONT, 22, "bold"),
}


def apply_theme(root):
    """Configure ttk styles for the whole application."""
    c = COLORS
    root.configure(bg=c["bg"])
    # Change Tk's built-in fonts (not the option database, which would override the ttk styles below).
    for name in ("TkDefaultFont", "TkTextFont", "TkMenuFont", "TkHeadingFont"):
        tkfont.nametofont(name).configure(family=FONT, size=10)
    root.option_add("*TCombobox*Listbox.font", FONTS["base"])
    root.option_add("*TCombobox*Listbox.selectBackground", c["primary"])

    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure(".", font=FONTS["base"], background=c["bg"], foreground=c["text"], bordercolor=c["border"],
                    focuscolor=c["primary"])

    # Frames and labels: "Card" variants sit on white cards.
    style.configure("TFrame", background=c["bg"])
    style.configure("Card.TFrame", background=c["card"])
    style.configure("TLabel", background=c["bg"])
    style.configure("Card.TLabel", background=c["card"])
    style.configure("Muted.TLabel", foreground=c["muted"])
    style.configure("CardMuted.TLabel", background=c["card"], foreground=c["muted"])
    style.configure("Field.TLabel", background=c["card"], foreground=c["muted"], font=FONTS["small_bold"])
    style.configure("H2.TLabel", font=FONTS["h2"])
    style.configure("CardH3.TLabel", background=c["card"], font=FONTS["h3"])
    style.configure("Alert.TLabel", background=c["card"], foreground=c["primary"], font=FONTS["bold"])

    # Tabs.
    style.configure("TNotebook", background=c["bg"], borderwidth=0, tabmargins=(12, 8, 12, 0))
    style.configure("TNotebook.Tab", padding=(18, 9), font=FONTS["bold"], background="#E4E7EE",
                    foreground=c["muted"], borderwidth=0)
    style.map("TNotebook.Tab", background=[("selected", c["card"]), ("active", "#ECEEF3")],
              foreground=[("selected", c["primary"]), ("active", c["text"])],
              expand=[("selected", (0, 2, 0, 0))])

    # Buttons: normal, accent (main action) and danger (delete).
    style.configure("TButton", padding=(14, 7), background=c["card"], bordercolor=c["border"],
                    lightcolor=c["card"], darkcolor=c["card"], relief="flat")
    style.map("TButton", background=[("active", "#F1F3F7"), ("pressed", "#E6E9EF")])
    style.configure("Accent.TButton", background=c["primary"], foreground="white", bordercolor=c["primary"],
                    lightcolor=c["primary"], darkcolor=c["primary"], font=FONTS["bold"])
    style.map("Accent.TButton", background=[("disabled", "#E7A9A9"), ("pressed", c["primary_dark"]),
                                            ("active", "#A82020")],
              foreground=[("disabled", "white")])
    style.configure("Danger.TButton", foreground=c["primary"], font=FONTS["bold"])

    # Input fields.
    for widget in ("TEntry", "TCombobox"):
        style.configure(widget, padding=5, fieldbackground="white", bordercolor=c["border"],
                        lightcolor=c["border"], darkcolor=c["border"], arrowsize=14)
        style.map(widget, bordercolor=[("focus", c["primary"])], lightcolor=[("focus", c["primary"])])
    style.map("TCombobox", fieldbackground=[("readonly", "white")], selectbackground=[("readonly", "white")],
              selectforeground=[("readonly", c["text"])])
    style.configure("TCheckbutton", background=c["card"])
    style.map("TCheckbutton", background=[("active", c["card"])], indicatorcolor=[("selected", c["primary"])])

    # Tables.
    style.configure("Treeview", background="white", fieldbackground="white", rowheight=30, font=FONTS["base"],
                    bordercolor=c["border"], borderwidth=0)
    style.configure("Treeview.Heading", background=c["heading"], foreground="white", font=FONTS["bold"],
                    padding=(6, 7), relief="flat", bordercolor=c["heading"])
    style.map("Treeview.Heading", background=[("active", "#3B4050")])
    style.map("Treeview", background=[("selected", c["select"])], foreground=[("selected", c["text"])])
    style.configure("Vertical.TScrollbar", troughcolor=c["bg"], background="#C9CED8", bordercolor=c["bg"],
                    arrowcolor=c["muted"], lightcolor="#C9CED8", darkcolor="#C9CED8")
    style.configure("Red.Horizontal.TProgressbar", background=c["primary"], troughcolor=c["primary_soft"],
                    bordercolor=c["primary_soft"], lightcolor=c["primary"], darkcolor=c["primary"])
    return style


class Card(tk.Frame):
    """A white panel with a thin border. Put child widgets inside `card.body`."""

    def __init__(self, parent, title=None, padding=14):
        super().__init__(parent, bg=COLORS["card"], highlightbackground=COLORS["border"], highlightthickness=1)
        if title:
            ttk.Label(self, text=title, style="CardH3.TLabel").pack(anchor="w", padx=padding, pady=(padding - 2, 0))
        self.body = ttk.Frame(self, style="Card.TFrame", padding=padding)
        self.body.pack(fill="both", expand=True)


class KpiCard(tk.Frame):
    """A small card with a coloured stripe, a caption, a big number and a note."""

    def __init__(self, parent, caption, color):
        super().__init__(parent, bg=COLORS["card"], highlightbackground=COLORS["border"], highlightthickness=1)
        tk.Frame(self, bg=color, width=5).pack(side="left", fill="y")
        inner = tk.Frame(self, bg=COLORS["card"], padx=14, pady=10)
        inner.pack(side="left", fill="both", expand=True)
        tk.Label(inner, text=caption.upper(), bg=COLORS["card"], fg=COLORS["muted"],
                 font=FONTS["small_bold"]).pack(anchor="w")
        self.value = tk.StringVar(value="-")
        self.note = tk.StringVar()
        tk.Label(inner, textvariable=self.value, bg=COLORS["card"], fg=color, font=FONTS["kpi"]).pack(anchor="w")
        tk.Label(inner, textvariable=self.note, bg=COLORS["card"], fg=COLORS["muted"],
                 font=FONTS["small"]).pack(anchor="w")

    def set(self, value, note=""):
        self.value.set(value)
        self.note.set(note)


def legend(parent, items, background):
    """A row of coloured squares with labels, e.g. what each row colour in a table means."""
    row = tk.Frame(parent, bg=background)
    for text, fill, outline in items:
        tk.Label(row, text="  ", bg=fill, highlightbackground=outline, highlightthickness=1).pack(side="left")
        tk.Label(row, text=text, bg=background, fg=COLORS["muted"], font=FONTS["small"]).pack(side="left", padx=(5, 14))
    return row


def draw_logo(parent, size=40):
    """A white blood drop drawn on the red header (no image files needed)."""
    canvas = tk.Canvas(parent, width=size, height=size, bg=COLORS["primary"], highlightthickness=0)
    s = size
    canvas.create_polygon(s * 0.5, s * 0.05, s * 0.2, s * 0.55, s * 0.8, s * 0.55, fill="white", outline="white")
    canvas.create_oval(s * 0.2, s * 0.32, s * 0.8, s * 0.92, fill="white", outline="white")
    canvas.create_text(s * 0.5, s * 0.64, text="+", fill=COLORS["primary"], font=(FONT, int(s * 0.32), "bold"))
    return canvas

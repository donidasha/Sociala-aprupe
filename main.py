# Importējam SQLite bibliotēku darbam ar datubāzi
import sqlite3 as db

# Importējam Tkinter grafiskajai lietotāja saskarnei
import tkinter as tk

# ttk – uzlaboti (skaistāki) Tkinter elementi
# messagebox – dialoglogi (apstiprinājumi, brīdinājumi)
from tkinter import ttk, messagebox


# Ceļš uz SQLite datubāzes failu
DB_PATH = "E:\\2025-2026\\12.klase\\Darja Oļehnoviča\\datubaze_3.db"

# Izveidojam savienojumu ar datubāzi
conn = db.connect(DB_PATH)

# Kursors – objekts SQL vaicājumu izpildei
cursor = conn.cursor()


# Iegūstam visu lietotāja tabulu nosaukumus (izņemot sistēmas tabulas)
cursor.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type='table' AND name NOT LIKE 'sqlite_%'
    ORDER BY name
""")

# Saglabājam tabulu nosaukumus sarakstā
tables = [row[0] for row in cursor.fetchall()]


# Izveidojam galveno programmas logu
root = tk.Tk()
root.title("Sociāla aprūpe")
root.geometry("1100x650")
root.configure(bg="#f4f6f8")


# Stila konfigurācija
style = ttk.Style()
try:
    style.theme_use("clam")  # Izvēlamies noformējuma tēmu
except:
    pass


# Fontu definīcijas
FONT = ("Segoe UI", 10)
FONT_BOLD = ("Segoe UI", 10, "bold")


# Vispārējie stili
style.configure(".", font=FONT, background="#f4f6f8")
style.configure("TFrame", background="#f4f6f8")
style.configure("TLabel", background="#f4f6f8", foreground="#333")


# Pogām
style.configure(
    "TButton",
    padding=6,
    background="#4a90e2",
    foreground="white",
    font=FONT_BOLD
)

# Pogas krāsa, kad pele ir virs tās
style.map("TButton", background=[("active", "#357ABD")])


# Izkrītošā saraksta (Combobox) stils
style.configure("TCombobox", padding=4)


# Tabulas (Treeview) stils
style.configure(
    "Treeview",
    background="white",
    foreground="#333",
    rowheight=26,
    fieldbackground="white",
    borderwidth=0
)

# Tabulas kolonnu virsraksti
style.configure(
    "Treeview.Heading",
    background="#e1e7ec",
    foreground="#000",
    font=FONT_BOLD,
    padding=6
)

# Iezīmētās rindas krāsas
style.map(
    "Treeview",
    background=[("selected", "#4a90e2")],
    foreground=[("selected", "white")]
)


# Programmas virsraksts
title_label = ttk.Label(
    root,
    text="Sociālās aprūpes datu pārvaldības sistēma",
    font=("Segoe UI", 16, "bold")
)
title_label.pack(pady=10)


# Augšējais panelis
top = ttk.Frame(root)
top.pack(fill="x", padx=10, pady=10)

ttk.Label(top, text="Tabula:").pack(side="left")


# Mainīgais izvēlētajai tabulai
table_var = tk.StringVar(value=tables[0] if tables else "")

# Izkrītošais saraksts ar tabulām
table_combo = ttk.Combobox(
    top,
    textvariable=table_var,
    values=tables,
    state="readonly",
    width=30
)
table_combo.pack(side="left", padx=10)


# Vidējā daļa – datu tabula
mid = ttk.Frame(root)
mid.pack(fill="both", expand=True, padx=10, pady=(0, 10))


# Treeview – tabula datu attēlošanai
tree = ttk.Treeview(mid, show="headings")
tree.pack(fill="both", expand=True, side="left")


# Vertikālā ritjosla
scroll = ttk.Scrollbar(mid, orient="vertical", command=tree.yview)
scroll.pack(fill="y", side="right")
tree.configure(yscrollcommand=scroll.set)


# Rindu krāsas (pāra / nepāra)
tree.tag_configure("even", background="#ffffff")
tree.tag_configure("odd", background="#f2f5f9")


# Apakšējā daļa
bottom = ttk.Frame(root)
bottom.pack(fill="x", padx=10, pady=10)

# Forma datu ievadei
form_frame = ttk.Frame(bottom)
form_frame.pack(fill="x")


# Vārdnīca ievades laukiem
entries = {}

# Kolonnu nosaukumi
columns = []


def load_table(*args):
    """
    Ielādē izvēlēto tabulu:
    - nolasa kolonnu struktūru
    - parāda datus
    - izveido ievades laukus
    """
    global columns, entries

    table = table_var.get()

    # Iegūstam informāciju par tabulas kolonnām
    cursor.execute(f"PRAGMA table_info({table})")
    info = cursor.fetchall()

    # Kolonnu nosaukumi
    columns = [col[1] for col in info]

    # Tabulas virsraksti
    tree["columns"] = columns
    for c in columns:
        tree.heading(c, text=c)
        tree.column(c, width=140, anchor="w")

    # Notīrām tabulu
    tree.delete(*tree.get_children())

    # Ielādējam datus no datubāzes
    cursor.execute(f"SELECT * FROM {table}")
    for i, row in enumerate(cursor.fetchall()):
        tag = "odd" if i % 2 else "even"
        tree.insert("", "end", values=row, tags=(tag,))

    # Notīrām ievades formu
    for w in form_frame.winfo_children():
        w.destroy()

    entries = {}

    # Izveidojam ievades laukus katrai kolonnai
    for i, c in enumerate(columns):
        ttk.Label(form_frame, text=c).grid(
            row=i // 3, column=(i % 3) * 2, sticky="w", padx=5, pady=4
        )

        e = ttk.Entry(form_frame, width=30)
        e.grid(
            row=i // 3, column=(i % 3) * 2 + 1, sticky="we", padx=5, pady=4
        )

        entries[c] = e


def add_row():
    """
    Pievieno jaunu ierakstu tabulai
    """
    table = table_var.get()
    values = []

    # Nolasa vērtības no ievades laukiem
    for c in columns:
        v = entries[c].get().strip()
        values.append(None if v == "" else v)

    # Apstiprinājuma logs
    confirm = messagebox.askyesno("Apstiprināt", "Pievienot jaunu ierakstu?")
    if not confirm:
        return

    # SQL INSERT vaicājums
    placeholders = ",".join("?" for _ in columns)
    cursor.execute(
        f"INSERT INTO {table} VALUES ({placeholders})",
        values
    )

    conn.commit()
    load_table()


def delete_selected():
    """
    Dzēš izvēlēto ierakstu
    """
    table = table_var.get()
    selected = tree.selection()

    if not selected:
        messagebox.showwarning("Brīdinājums", "Nav izvēlēta rinda")
        return

    if not messagebox.askyesno("Apstiprināt", "Dzēst izvēlēto ierakstu?"):
        return

    # Iegūstam izvēlētās rindas datus
    row = tree.item(selected[0], "values")

    # Pieņemam, ka pirmā kolonna ir primārā atslēga
    pk_col = columns[0]
    pk_val = row[0]

    cursor.execute(
        f"DELETE FROM {table} WHERE {pk_col} = ?",
        (pk_val,)
    )

    conn.commit()
    load_table()


# Pogas
btns = ttk.Frame(bottom)
btns.pack(fill="x", pady=10)

ttk.Button(btns, text="🔄 Atjaunot", command=load_table).pack(side="left")
ttk.Button(btns, text="➕ Pievienot", command=add_row).pack(side="left", padx=8)
ttk.Button(btns, text="🗑 Dzēst izvēlēto", command=delete_selected).pack(side="left")


# Mainot tabulu – pārlādējam datus
table_combo.bind("<<ComboboxSelected>>", load_table)


# Ielādējam pirmo tabulu programmas startā
if tables:
    load_table()


# Palaižam lietotni
root.mainloop()

# Aizveram savienojumu ar datubāzi
conn.close()

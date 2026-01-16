import tkinter as tk
from tkinter import messagebox, ttk
import sqlite3

# --- 1. CONFIGURARE BAZĂ DE DATE ---
def init_db():
    conn = sqlite3.connect('scoala.db')
    c = conn.cursor()
    # Tabel Studenti
    c.execute('''CREATE TABLE IF NOT EXISTS studenti (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nume TEXT,
                    prenume TEXT,
                    clasa TEXT)''')
    # Tabel Note
    c.execute('''CREATE TABLE IF NOT EXISTS note (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_student INTEGER,
                    materie TEXT,
                    nota INTEGER,
                    FOREIGN KEY(id_student) REFERENCES studenti(id))''')
    conn.commit()
    conn.close()

# --- 2. FUNCȚII LOGICĂ (BACKEND) ---
def db_adauga_student(nume, prenume, clasa):
    conn = sqlite3.connect('scoala.db')
    c = conn.cursor()
    c.execute("INSERT INTO studenti (nume, prenume, clasa) VALUES (?, ?, ?)", (nume, prenume, clasa))
    conn.commit()
    conn.close()

def db_adauga_nota(id_student, materie, nota):
    conn = sqlite3.connect('scoala.db')
    c = conn.cursor()
    c.execute("INSERT INTO note (id_student, materie, nota) VALUES (?, ?, ?)", (id_student, materie, nota))
    conn.commit()
    conn.close()

def db_get_studenti():
    conn = sqlite3.connect('scoala.db')
    c = conn.cursor()
    c.execute("SELECT * FROM studenti")
    rows = c.fetchall()
    conn.close()
    return rows

def db_get_note_student(id_student):
    conn = sqlite3.connect('scoala.db')
    c = conn.cursor()
    c.execute("SELECT id, materie, nota FROM note WHERE id_student = ?", (id_student,))
    rows = c.fetchall()
    conn.close()
    return rows

# --- 3. INTERFAȚA GRAFICĂ (GUI) ---
class CatalogApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Catalog Școlar Digital v2")
        self.root.geometry("900x500")
        
        # Variabile
        self.selected_student_id = None

        # --- Zona Stânga: Adăugare și Listă Elevi ---
        self.frame_stanga = tk.LabelFrame(root, text="Administrare Elevi", padx=10, pady=10)
        self.frame_stanga.pack(side="left", fill="both", expand=True, padx=10, pady=10)

        tk.Label(self.frame_stanga, text="Nume:").grid(row=0, column=0)
        self.ent_nume = tk.Entry(self.frame_stanga)
        self.ent_nume.grid(row=0, column=1)

        tk.Label(self.frame_stanga, text="Prenume:").grid(row=1, column=0)
        self.ent_prenume = tk.Entry(self.frame_stanga)
        self.ent_prenume.grid(row=1, column=1)

        tk.Label(self.frame_stanga, text="Clasa:").grid(row=2, column=0)
        self.ent_clasa = tk.Entry(self.frame_stanga)
        self.ent_clasa.grid(row=2, column=1)

        tk.Button(self.frame_stanga, text="Adaugă Elev", command=self.adauga_elev).grid(row=3, columnspan=2, pady=10)

        tk.Label(self.frame_stanga, text="Lista Elevi (Click pentru note):").grid(row=4, columnspan=2)
        self.list_elevi = tk.Listbox(self.frame_stanga, width=40)
        self.list_elevi.grid(row=5, columnspan=2)
        self.list_elevi.bind('<<ListboxSelect>>', self.incarca_note)

        # --- Zona Dreapta: Note ---
        self.frame_dreapta = tk.LabelFrame(root, text="Carnet de Note", padx=10, pady=10)
        self.frame_dreapta.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        self.lbl_info_elev = tk.Label(self.frame_dreapta, text="Selectați un elev", font=("Arial", 10, "bold"))
        self.lbl_info_elev.pack()

        # Input Note
        input_note_frame = tk.Frame(self.frame_dreapta)
        input_note_frame.pack(pady=5)
        
        tk.Label(input_note_frame, text="Materie:").pack(side="left")
        self.ent_materie = tk.Entry(input_note_frame, width=10)
        self.ent_materie.pack(side="left", padx=5)
        
        tk.Label(input_note_frame, text="Nota:").pack(side="left")
        self.ent_nota = tk.Entry(input_note_frame, width=5)
        self.ent_nota.pack(side="left", padx=5)
        
        tk.Button(input_note_frame, text="Adaugă Nota", command=self.adauga_nota_elev).pack(side="left")

        # Tabel Treeview pentru Note
        self.tree_note = ttk.Treeview(self.frame_dreapta, columns=("Materie", "Nota"), show='headings')
        self.tree_note.heading("Materie", text="Materie")
        self.tree_note.heading("Nota", text="Nota")
        self.tree_note.pack(fill="both", expand=True)

        self.refresh_lista_elevi()

    def adauga_elev(self):
        nume = self.ent_nume.get()
        prenume = self.ent_prenume.get()
        clasa = self.ent_clasa.get()
        if nume and prenume:
            db_adauga_student(nume, prenume, clasa)
            self.refresh_lista_elevi()
            self.ent_nume.delete(0, tk.END)
            self.ent_prenume.delete(0, tk.END)
        else:
            messagebox.showwarning("Atenție", "Completați toate câmpurile!")

    def refresh_lista_elevi(self):
        self.list_elevi.delete(0, tk.END)
        for row in db_get_studenti():
            # Format: ID - Nume Prenume (Clasa)
            self.list_elevi.insert(tk.END, f"{row[0]} | {row[1]} {row[2]} ({row[3]})")

    def incarca_note(self, event):
        selection = self.list_elevi.curselection()
        if selection:
            index = selection[0]
            data = self.list_elevi.get(index)
            self.selected_student_id = data.split(" | ")[0]
            self.lbl_info_elev.config(text=f"Note pentru: {data.split(' | ')[1]}")
            self.refresh_tabel_note()

    def refresh_tabel_note(self):
        for i in self.tree_note.get_children():
            self.tree_note.delete(i)
        if self.selected_student_id:
            for row in db_get_note_student(self.selected_student_id):
                # row[1] este materia, row[2] este nota
                self.tree_note.insert('', tk.END, values=(row[1], row[2]))

    def adauga_nota_elev(self):
        if not self.selected_student_id:
            messagebox.showwarning("Eroare", "Selectați un elev din listă!")
            return
        materie = self.ent_materie.get()
        nota = self.ent_nota.get()
        if materie and nota:
            db_adauga_nota(self.selected_student_id, materie, nota)
            self.refresh_tabel_note()
            self.ent_materie.delete(0, tk.END)
            self.ent_nota.delete(0, tk.END)

# --- 4. LANSARE APLICAȚIE ---
if __name__ == "__main__":
    init_db()
    root = tk.Tk()
    app = CatalogApp(root)
    root.mainloop()
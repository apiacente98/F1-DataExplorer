
import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt

# Creazione della finestra principale
root = tk.Tk()
root.title("F1 Data Explorer")
root.geometry("850x600")

# Titolo dell'applicativo
title = ttk.Label(
    root,
    text="F1 Data Explorer",
    font=("Arial", 24, "bold")
)
title.pack(pady=20)

# Etichetta del menu
ttk.Label(
    root,
    text="Seleziona un'operazione:"
).pack(pady=5)

# Operazioni disponibili
operazioni = [
    "Visualizza informazioni di un pilota",
    "Visualizza informazioni di una scuderia",
    "Visualizza informazioni di un circuito",
    "Visualizza Gran Premi per stagione",
    "Visualizza risultati di una gara",
    "Visualizza classifica piloti",
    "Visualizza scuderie di un pilota",
    "Visualizza vittorie di un pilota per stagione",
    "Inserisci dati (CREATE)",
    "Consulta dati (READ)",
    "Modifica dati (UPDATE)",
    "Elimina dati (DELETE)"
]

# Menu a tendina
menu = ttk.Combobox(
    root,
    values=operazioni,
    state="readonly",
    width=55
)
menu.set("Seleziona un'operazione")
menu.pack(pady=10)

# Area dedicata ai parametri
frame_parametri = ttk.Frame(root)
frame_parametri.pack(pady=15)

# Parametri richiesti dalle operazioni
parametri = {
    operazioni[0]: ["Nome", "Cognome"],
    operazioni[1]: ["Nome scuderia"],
    operazioni[2]: ["Nome circuito"],
    operazioni[3]: ["Anno"],
    operazioni[4]: ["Anno", "Gran Premio"],
    operazioni[5]: ["Anno"],
    operazioni[6]: ["Nome", "Cognome"],
    operazioni[7]: ["Nome", "Cognome"],
    operazioni[8]: ["Collection"],
    operazioni[9]: ["Collection", "Identificativo"],
    operazioni[10]: ["Collection", "Identificativo"],
    operazioni[11]: ["Collection", "Identificativo"]
}

campi = {}


# Visualizzazione dinamica dei campi
def mostra_parametri(event):
    for widget in frame_parametri.winfo_children():
        widget.destroy()

    campi.clear()

    # Rimozione dei risultati della selezione precedente
    for riga in tabella.get_children():
        tabella.delete(riga)

    for i, parametro in enumerate(parametri.get(menu.get(), [])):
        ttk.Label(
            frame_parametri,
            text=parametro + ":"
        ).grid(row=i, column=0, padx=10, pady=5)

        campo = ttk.Entry(frame_parametri, width=30)
        campo.grid(row=i, column=1, padx=10, pady=5)

        campi[parametro] = campo


# Funzione di esecuzione dell'operazione
def esegui_operazione():
    operazione = menu.get()

    # Controllo dell'operazione selezionata
    if operazione not in operazioni:
        messagebox.showwarning(
            "Attenzione",
            "Selezionare un'operazione."
        )
        return

    # Acquisizione dei parametri
    valori = {
        nome: campo.get().strip()
        for nome, campo in campi.items()
    }

    # Controllo dei campi obbligatori
    if any(not valore for valore in valori.values()):
        messagebox.showwarning(
            "Attenzione",
            "Compilare tutti i campi richiesti."
        )
        return

    # Rimozione dei risultati precedenti
    for riga in tabella.get_children():
        tabella.delete(riga)

    # Risultati dimostrativi del prototipo
    if (
        operazione == operazioni[6]
        and valori["Nome"].lower() == "lewis"
        and valori["Cognome"].lower() == "hamilton"
    ):
        tabella.insert(
            "", "end",
            values=("Lewis Hamilton", "McLaren")
        )

        tabella.insert(
            "", "end",
            values=("Lewis Hamilton", "Mercedes")
        )

    elif (
        operazione == operazioni[7]
        and valori["Nome"].lower() == "lewis"
        and valori["Cognome"].lower() == "hamilton"
    ):
        # Dati dimostrativi
        stagioni = ["2017", "2018", "2019", "2020", "2021"]
        vittorie = [9, 11, 11, 11, 8]

        # Creazione del grafico
        plt.figure(figsize=(7, 4))
        plt.bar(stagioni, vittorie)
        plt.title("Lewis Hamilton - Vittorie per stagione (demo)")
        plt.xlabel("Stagione")
        plt.ylabel("Numero di vittorie")
        plt.tight_layout()
        plt.show(block=False)

    else:
        messagebox.showinfo(
            "Prototipo",
            "Risultati dimostrativi non disponibili."
        )


# Pulsante di esecuzione
pulsante = ttk.Button(
    root,
    text="Esegui operazione",
    command=esegui_operazione
)
pulsante.pack(pady=10)

# Area dedicata ai risultati
frame_risultati = ttk.Frame(root)
frame_risultati.pack(
    pady=20, padx=30, fill="both", expand=True
)

# Titolo dell'area dei risultati
ttk.Label(
    frame_risultati,
    text="Risultati",
    font=("Arial", 14, "bold")
).pack(pady=5)

# Tabella dei risultati
tabella = ttk.Treeview(
    frame_risultati,
    columns=("Pilota", "Scuderia"),
    show="headings",
    height=8
)

tabella.heading("Pilota", text="Pilota")
tabella.heading("Scuderia", text="Scuderia")

tabella.column("Pilota", anchor="center")
tabella.column("Scuderia", anchor="center")

tabella.pack(fill="both", expand=True)

# Collegamento del menu alla funzione
menu.bind("<<ComboboxSelected>>", mostra_parametri)

# Avvio dell'interfaccia grafica
root.mainloop()

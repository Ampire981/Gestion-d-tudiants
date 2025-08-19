import tkinter as tk
from tkinter import ttk, messagebox
from database import DatabaseManager

class StudentApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Gestionnaire d'Étudiants")
        self.root.geometry("800x600")
        self.db = DatabaseManager()
        if not self.db.connect():
            messagebox.showerror("Erreur", "Impossible de se connecter à la base de données")
            return

        self.create_widgets()
        self.actualiser_liste()

    def create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        # Configuration du redimensionnement
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)

        # Titre
        title_label = ttk.Label(main_frame, text="Gestionnaire d'Étudiants",
            font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))

        # Frame pour les champs de saisie
        input_frame = ttk.LabelFrame(main_frame, text="Informations Étudiant", padding="10")
        input_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 20))

        # Champs de saisie
        ttk.Label(input_frame, text="Nom:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.nom_entry = ttk.Entry(input_frame, width=50)
        self.nom_entry.grid(row=0, column=1, padx=5)
        ttk.Label(input_frame, text="Prénom:").grid(row=0, column=2, sticky=tk.W, padx=(10, 5))
        self.prenom_entry = ttk.Entry(input_frame, width=50)
        self.prenom_entry.grid(row=0, column=3, padx=5)
        ttk.Label(input_frame, text="Âge:").grid(row=1, column=0, sticky=tk.W, padx=(0, 5))
        self.age_entry = ttk.Entry(input_frame, width=50)
        self.age_entry.grid(row=1, column=1, padx=5, pady=5)
        ttk.Label(input_frame, text="Email:").grid(row=1, column=2, sticky=tk.W, padx=(10, 5))
        self.email_entry = ttk.Entry(input_frame, width=50)
        self.email_entry.grid(row=1, column=3, padx=5, pady=5)
        ttk.Label(input_frame, text="Filière:").grid(row=2, column=0, sticky=tk.W, padx=(0, 5))
        self.filiere_combobox = ttk.Combobox(input_frame, width=47, values=[
        "Informatique", "Mathématiques", "Physique", "Chimie", "Biologie"
        ])
        self.filiere_combobox.grid(row=2, column=1, padx=5, pady=5)

        # Frame pour les boutons
        button_frame = ttk.Frame(input_frame)
        button_frame.grid(row=3, column=0, columnspan=4, pady=10)
        ttk.Button(button_frame, text="Ajouter", command=self.ajouter_etudiant).pack(side=tk.LEFT,
            padx=5)
        ttk.Button(button_frame, text="Modifier", command=self.modifier_etudiant).pack(side=tk.LEFT,
            padx=5)
        ttk.Button(button_frame, text="Supprimer",
        command=self.supprimer_etudiant).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Effacer", command=self.effacer_champs).pack(side=tk.LEFT,
            padx=5)

        # Frame pour la recherche
        search_frame = ttk.Frame(main_frame)
        search_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        ttk.Label(search_frame, text="Rechercher:").pack(side=tk.LEFT)
        self.search_entry = ttk.Entry(search_frame, width=82)
        self.search_entry.pack(side=tk.LEFT, padx=5)
        ttk.Button(search_frame, text="Rechercher", command=self.rechercher).pack(side=tk.LEFT,
        padx=5)
        ttk.Button(search_frame, text="Actualiser", command=self.actualiser_liste).pack(side=tk.LEFT,
        padx=5)

        # Treeview pour afficher les étudiants
        self.tree = ttk.Treeview(main_frame, columns=('ID', 'Nom', 'Prénom', 'Âge', 'Email', 'Filière',
        'Date'), show='headings')
        self.tree.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Configuration des colonnes
        columns_config = [
        ('ID', 50), ('Nom', 100), ('Prénom', 100), ('Âge', 50),
        ('Email', 200), ('Filière', 120), ('Date', 100)
        ]
        for col, width in columns_config:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width)

            # Scrollbar pour le Treeview
            scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=self.tree.yview)
            scrollbar.grid(row=3, column=3, sticky=(tk.N, tk.S))
            self.tree.configure(yscrollcommand=scrollbar.set)

            # Événement de sélection dans le Treeview
            self.tree.bind('<<TreeviewSelect>>', self.on_select)

    def ajouter_etudiant(self):
        if self.valider_champs():
            nom = self.nom_entry.get()
            prenom = self.prenom_entry.get()
            age = int(self.age_entry.get())
            email = self.email_entry.get()
            filiere = self.filiere_combobox.get()
        if self.db.ajouter_etudiant(nom, prenom, age, email, filiere):
            messagebox.showinfo("Succès", "Étudiant ajouté avec succès!")
            self.effacer_champs()
            self.actualiser_liste()
        else:
            messagebox.showerror("Erreur", "Erreur lors de l'ajout de l'étudiant")

    def modifier_etudiant(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Attention", "Veuillez sélectionner un étudiant à modifier")
            return
        if self.valider_champs():
            item = self.tree.item(selected_item)
            id_etudiant = item['values'][0]
            nom = self.nom_entry.get()
            prenom = self.prenom_entry.get()
            age = int(self.age_entry.get())
            email = self.email_entry.get()
            filiere = self.filiere_combobox.get()
        if self.db.modifier_etudiant(id_etudiant, nom, prenom, age, email, filiere):
            messagebox.showinfo("Succès", "Étudiant modifié avec succès!")
            self.effacer_champs()
            self.actualiser_liste()
        else:
            messagebox.showerror("Erreur", "Erreur lors de la modification")

    def supprimer_etudiant(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Attention", "Veuillez sélectionner un étudiant à supprimer")
            return
        if messagebox.askyesno("Confirmation", "Êtes-vous sûr de vouloir supprimer cet étudiant?"):
            item = self.tree.item(selected_item)
            id_etudiant = item['values'][0]
        if self.db.supprimer_etudiant(id_etudiant):
            messagebox.showinfo("Succès", "Étudiant supprimé avec succès!")
            self.effacer_champs()
            self.actualiser_liste()
        else:
            messagebox.showerror("Erreur", "Erreur lors de la suppression")

    def rechercher(self):
        terme = self.search_entry.get()
        if terme:
            etudiants = self.db.rechercher_etudiants(terme)
            self.afficher_etudiants(etudiants)
        else:
            self.actualiser_liste()

    def actualiser_liste(self):
        etudiants = self.db.lire_etudiants()
        self.afficher_etudiants(etudiants)

    def afficher_etudiants(self, etudiants):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for etudiant in etudiants:
            self.tree.insert('', 'end', values=etudiant)

    def on_select(self, event):
        selected_item = self.tree.selection()
        if selected_item:
            item = self.tree.item(selected_item)
            values = item['values']

            self.nom_entry.delete(0, tk.END)
            self.nom_entry.insert(0, values[1])

            self.prenom_entry.delete(0, tk.END)
            self.prenom_entry.insert(0, values[2])

            self.age_entry.delete(0, tk.END)
            self.age_entry.insert(0, values[3])

            self.email_entry.delete(0, tk.END)
            self.email_entry.insert(0, values[4])

            self.filiere_combobox.set(values[5])

    def effacer_champs(self):
        self.nom_entry.delete(0, tk.END)
        self.prenom_entry.delete(0, tk.END)
        self.age_entry.delete(0, tk.END)
        self.email_entry.delete(0, tk.END)
        self.filiere_combobox.set('')

    def valider_champs(self):
        if not all([self.nom_entry.get(), self.prenom_entry.get(),
            self.age_entry.get(), self.email_entry.get(),
            self.filiere_combobox.get()]):
            messagebox.showerror("Erreur", "Tous les champs sont obligatoires!")
            return False
        try:
            int(self.age_entry.get())
        except ValueError:
            messagebox.showerror("Erreur", "L'âge doit être un nombre!")
            return False

        return True

    def __del__(self):
        if hasattr(self, 'db'):
            self.db.disconnect()
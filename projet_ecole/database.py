import mysql.connector
from config import DB_CONFIG

class DatabaseManager:
    def __init__(self):
        self.connection = None
        self.cursor = None
    def connect(self):
        try:
            self.connection = mysql.connector.connect(**DB_CONFIG)
            self.cursor = self.connection.cursor()
            return True
        except mysql.connector.Error as e:
            print(f"Erreur de connexion : {e}")
            return False

    def disconnect(self):
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()

    def ajouter_etudiant(self, nom, prenom, age, email, filiere):
        try:
            query = """INSERT INTO etudiants (nom, prenom, age, email, filiere, date_inscription)
                VALUES (%s, %s, %s, %s, %s, CURDATE())"""
            values = (nom, prenom, age, email, filiere)
            self.cursor.execute(query, values)
            self.connection.commit()
            return True
        except mysql.connector.Error as e:
            print(f"Erreur lors de l'ajout : {e}")
            return False

    def lire_etudiants(self):
        try:
            self.cursor.execute("SELECT * FROM etudiants")
            return self.cursor.fetchall()
        except mysql.connector.Error as e:
            print(f"Erreur de lecture : {e}")
            return []

    def modifier_etudiant(self, id_etudiant, nom, prenom, age, email, filiere):
        try:
            query = """UPDATE etudiants
            SET nom=%s, prenom=%s, age=%s, email=%s, filiere=%s
            WHERE id=%s"""
            values = (nom, prenom, age, email, filiere, id_etudiant)
            self.cursor.execute(query, values)
            self.connection.commit()
            return True
        except mysql.connector.Error as e:
            print(f"Erreur de modification : {e}")
            return False

    def supprimer_etudiant(self, id_etudiant):
        try:
            query = "DELETE FROM etudiants WHERE id = %s"
            self.cursor.execute(query, (id_etudiant,))
            self.connection.commit()
            return True
        except mysql.connector.Error as e:
            print(f"Erreur de suppression : {e}")
            return False

    def rechercher_etudiants(self, terme_recherche):
        try:
            query = """SELECT * FROM etudiants
            WHERE nom LIKE %s OR prenom LIKE %s"""
            terme = f"%{terme_recherche}%"
            self.cursor.execute(query, (terme, terme))
            return self.cursor.fetchall()
        except mysql.connector.Error as e:
            print(f"Erreur de recherche : {e}")
            return []
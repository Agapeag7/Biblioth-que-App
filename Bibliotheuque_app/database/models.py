from datetime import datetime, date
from bson import ObjectId

class Book:
    def __init__(self, titre, auteur_id, isbn, genre, annee_publication, exemplaires_disponibles):
        self._id = ObjectId()
        self.titre = titre
        self.auteur_id = auteur_id
        self.isbn = isbn
        self.genre = genre
        self.annee_publication = annee_publication
        self.exemplaires_disponibles = exemplaires_disponibles
        self.date_creation = datetime.now()
    
    def to_dict(self):
        return {
            "_id": self._id,
            "titre": self.titre,
            "auteur_id": self.auteur_id,
            "isbn": self.isbn,
            "genre": self.genre,
            "annee_publication": self.annee_publication,
            "exemplaires_disponibles": self.exemplaires_disponibles,
            "date_creation": self.date_creation
        }

class Author:
    def __init__(self, nom, prenom, nationalite, date_naissance):
        self._id = ObjectId()
        self.nom = nom
        self.prenom = prenom
        self.nationalite = nationalite
        
        if isinstance(date_naissance, date):
            self.date_naissance = datetime.combine(date_naissance, datetime.min.time())
        else:
            self.date_naissance = date_naissance
            
        self.date_creation = datetime.now()
    
    def to_dict(self):
        return {
            "_id": self._id,
            "nom": self.nom,
            "prenom": self.prenom,
            "nationalite": self.nationalite,
            "date_naissance": self.date_naissance,
            "date_creation": self.date_creation
        }

class Reader:
    def __init__(self, nom, prenom, email, telephone, adresse):
        self._id = ObjectId()
        self.nom = nom
        self.prenom = prenom
        self.email = email
        self.telephone = telephone
        self.adresse = adresse
        self.date_inscription = datetime.now()
    
    def to_dict(self):
        return {
            "_id": self._id,
            "nom": self.nom,
            "prenom": self.prenom,
            "email": self.email,
            "telephone": self.telephone,
            "adresse": self.adresse,
            "date_inscription": self.date_inscription
        }

class Loan:
    def __init__(self, livre_id, lecteur_id, date_emprunt, date_retour_prevue):
        self._id = ObjectId()
        self.livre_id = livre_id
        self.lecteur_id = lecteur_id
        
        if isinstance(date_emprunt, date):
            self.date_emprunt = datetime.combine(date_emprunt, datetime.min.time())
        else:
            self.date_emprunt = date_emprunt
            
        if isinstance(date_retour_prevue, date):
            self.date_retour_prevue = datetime.combine(date_retour_prevue, datetime.min.time())
        else:
            self.date_retour_prevue = date_retour_prevue
            
        self.date_retour = None
        self.statut = "emprunté"
    
    def to_dict(self):
        return {
            "_id": self._id,
            "livre_id": self.livre_id,
            "lecteur_id": self.lecteur_id,
            "date_emprunt": self.date_emprunt,
            "date_retour_prevue": self.date_retour_prevue,
            "date_retour": self.date_retour,
            "statut": self.statut
        }


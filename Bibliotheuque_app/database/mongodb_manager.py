from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, DuplicateKeyError
from datetime import datetime, date
from bson import ObjectId
from .models import Book, Author, Reader, Loan

class MongoDBManager:
    def __init__(self, connection_string="mongodb://localhost:27017/", db_name="bibliotheque"):
        self.client = None
        self.db = None
        self.connection_string = connection_string
        self.db_name = db_name

    def convert_date_to_datetime(self, date_obj):
        if isinstance(date_obj, date):
            return datetime.combine(date_obj, datetime.min.time())
        return date_obj

    def convert_datetime_to_date(self, datetime_obj):
        if isinstance(datetime_obj, datetime):
            return datetime_obj.date()
        return datetime_obj


    def connect(self):
        try:
            self.client = MongoClient(self.connection_string)
            self.db = self.client[self.db_name]
            self._create_indexes()
            print("Connecté à MongoDB avec succès")
            return True
        except ConnectionFailure:
            print("Échec de connexion à MongoDB")
            return False
    
    def _create_indexes(self):
        self.db.books.create_index("isbn", unique=True)
        self.db.readers.create_index("email", unique=True)
        self.db.loans.create_index([("livre_id", 1), ("statut", 1)])
        self.db.loans.create_index([("lecteur_id", 1), ("statut", 1)])
    
    def disconnect(self):
        if self.client:
            self.client.close()
            print("Déconnecté de MongoDB")
    
    def create_book(self, book_data):
        try:
            result = self.db.books.insert_one(book_data.to_dict())
            return result.inserted_id
        except DuplicateKeyError:
            raise ValueError("Un livre avec cet ISBN existe déjà")
    
    def get_all_books(self):
        return list(self.db.books.find().sort("titre", 1))
    
    def get_book_by_id(self, book_id):
        return self.db.books.find_one({"_id": ObjectId(book_id)})
    
    def get_book_by_isbn(self, isbn):
        return self.db.books.find_one({"isbn": isbn})
    
    def update_book(self, book_id, update_data):
        return self.db.books.update_one(
            {"_id": ObjectId(book_id)}, 
            {"$set": update_data}
        )
    
    def delete_book(self, book_id):
        return self.db.books.delete_one({"_id": ObjectId(book_id)})
    
    def create_author(self, author_data):
        result = self.db.authors.insert_one(author_data.to_dict())
        return result.inserted_id
    
    def get_all_authors(self):
        authors = list(self.db.authors.find().sort("nom", 1))
        for author in authors:
            if author.get('date_naissance'):
                author['date_naissance'] = self.convert_datetime_to_date(author['date_naissance'])
        return authors
    
    def get_author_by_id(self, author_id):
        author = self.db.authors.find_one({"_id": ObjectId(author_id)})
        if author and author.get('date_naissance'):
            author['date_naissance'] = self.convert_datetime_to_date(author['date_naissance'])
        return author
    
    def update_author(self, author_id, update_data):
        if 'date_naissance' in update_data:
            update_data['date_naissance'] = self.convert_date_to_datetime(update_data['date_naissance'])
        
        return self.db.authors.update_one(
            {"_id": ObjectId(author_id)}, 
            {"$set": update_data}
        )
    
    def delete_author(self, author_id):
        return self.db.authors.delete_one({"_id": ObjectId(author_id)})
    
    def create_reader(self, reader_data):
        try:
            result = self.db.readers.insert_one(reader_data.to_dict())
            return result.inserted_id
        except DuplicateKeyError:
            raise ValueError("Un lecteur avec cet email existe déjà")
    
    def get_all_readers(self):
        readers = list(self.db.readers.find().sort("nom", 1))
        for reader in readers:
            if reader.get('date_inscription'):
                reader['date_inscription'] = self.convert_datetime_to_date(reader['date_inscription'])
        return readers
    
    def get_reader_by_id(self, reader_id):
        reader = self.db.readers.find_one({"_id": ObjectId(reader_id)})
        if reader and reader.get('date_inscription'):
            reader['date_inscription'] = self.convert_datetime_to_date(reader['date_inscription'])
        return reader
    
    def update_reader(self, reader_id, update_data):
        return self.db.readers.update_one(
            {"_id": ObjectId(reader_id)}, 
            {"$set": update_data}
        )
    
    def delete_reader(self, reader_id):
        return self.db.readers.delete_one({"_id": ObjectId(reader_id)})

    
    def create_loan(self, loan_data):
        book = self.get_book_by_id(loan_data.livre_id)
        if not book or book['exemplaires_disponibles'] <= 0:
            raise ValueError("Livre non disponible")
        
        result = self.db.loans.insert_one(loan_data.to_dict())
        
        self.db.books.update_one(
            {"_id": ObjectId(loan_data.livre_id)},
            {"$inc": {"exemplaires_disponibles": -1}}
        )
        
        return result.inserted_id
    
    def get_all_loans(self):
        loans = list(self.db.loans.find().sort("date_emprunt", -1))
        for loan in loans:
            if loan.get('date_emprunt'):
                loan['date_emprunt'] = self.convert_datetime_to_date(loan['date_emprunt'])
            if loan.get('date_retour_prevue'):
                loan['date_retour_prevue'] = self.convert_datetime_to_date(loan['date_retour_prevue'])
            if loan.get('date_retour'):
                loan['date_retour'] = self.convert_datetime_to_date(loan['date_retour'])
        return loans
    
    def get_loan_by_id(self, loan_id):
        loan = self.db.loans.find_one({"_id": ObjectId(loan_id)})
        if loan:
            if loan.get('date_emprunt'):
                loan['date_emprunt'] = self.convert_datetime_to_date(loan['date_emprunt'])
            if loan.get('date_retour_prevue'):
                loan['date_retour_prevue'] = self.convert_datetime_to_date(loan['date_retour_prevue'])
            if loan.get('date_retour'):
                loan['date_retour'] = self.convert_datetime_to_date(loan['date_retour'])
        return loan
    
    def return_book(self, loan_id):
        loan = self.get_loan_by_id(loan_id)
        if not loan:
            raise ValueError("Emprunt non trouvé")
        
        return_date = datetime.now()
        result = self.db.loans.update_one(
            {"_id": ObjectId(loan_id)}, 
            {"$set": {"date_retour": return_date, "statut": "retourné"}}
        )
        
        self.db.books.update_one(
            {"_id": ObjectId(loan['livre_id'])},
            {"$inc": {"exemplaires_disponibles": 1}}
        )
        
        return result.modified_count

    
    def get_books_by_author(self, author_id):
        return list(self.db.books.find({"auteur_id": ObjectId(author_id)}))
    
    def get_active_loans(self):
        loans = list(self.db.loans.find({"statut": "emprunté"}))
        for loan in loans:
            if loan.get('date_emprunt'):
                loan['date_emprunt'] = self.convert_datetime_to_date(loan['date_emprunt'])
            if loan.get('date_retour_prevue'):
                loan['date_retour_prevue'] = self.convert_datetime_to_date(loan['date_retour_prevue'])
        return loans
    
    def get_reader_loans(self, reader_id):
        loans = list(self.db.loans.find({"lecteur_id": ObjectId(reader_id)}))
        for loan in loans:
            if loan.get('date_emprunt'):
                loan['date_emprunt'] = self.convert_datetime_to_date(loan['date_emprunt'])
            if loan.get('date_retour_prevue'):
                loan['date_retour_prevue'] = self.convert_datetime_to_date(loan['date_retour_prevue'])
            if loan.get('date_retour'):
                loan['date_retour'] = self.convert_datetime_to_date(loan['date_retour'])
        return loans

    
    def get_book_loans(self, book_id):
        return list(self.db.loans.find({"livre_id": ObjectId(book_id)}))
    
    def search_books(self, search_term):
        regex = {"$regex": search_term, "$options": "i"}
        return list(self.db.books.find({
            "$or": [
                {"titre": regex},
                {"isbn": regex},
                {"genre": regex}
            ]
        }))
    
    def search_readers(self, search_term):
        regex = {"$regex": search_term, "$options": "i"}
        return list(self.db.readers.find({
            "$or": [
                {"nom": regex},
                {"prenom": regex},
                {"email": regex}
            ]
        }))
    
    def get_books_with_authors(self):
        pipeline = [
            {
                "$lookup": {
                    "from": "authors",
                    "localField": "auteur_id",
                    "foreignField": "_id",
                    "as": "auteur"
                }
            },
            {
                "$unwind": "$auteur"
            },
            {
                "$project": {
                    "titre": 1,
                    "isbn": 1,
                    "genre": 1,
                    "annee_publication": 1,
                    "exemplaires_disponibles": 1,
                    "auteur_nom": {"$concat": ["$auteur.prenom", " ", "$auteur.nom"]}
                }
            }
        ]
        return list(self.db.books.aggregate(pipeline))
    
    def get_loans_with_details(self):
        pipeline = [
            {
                "$lookup": {
                    "from": "books",
                    "localField": "livre_id",
                    "foreignField": "_id",
                    "as": "livre"
                }
            },
            {
                "$lookup": {
                    "from": "readers",
                    "localField": "lecteur_id",
                    "foreignField": "_id",
                    "as": "lecteur"
                }
            },
            {
                "$unwind": "$livre"
            },
            {
                "$unwind": "$lecteur"
            },
            {
                "$project": {
                    "date_emprunt": 1,
                    "date_retour_prevue": 1,
                    "date_retour": 1,
                    "statut": 1,
                    "livre_titre": "$livre.titre",
                    "lecteur_nom": {"$concat": ["$lecteur.prenom", " ", "$lecteur.nom"]}
                }
            }
        ]
        return list(self.db.loans.aggregate(pipeline))

from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QComboBox, QPushButton, QMessageBox,
                             QSpinBox, QFormLayout)
from PyQt5.QtCore import Qt
from database.models import Book

class BookDialog(QDialog):
    def __init__(self, db_manager, parent=None, book_id=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.book_id = book_id
        self.init_ui()
        self.load_data()
        
    def init_ui(self):
        self.setWindowTitle("Ajouter un Livre" if not self.book_id else "Modifier le Livre")
        self.setModal(True)
        self.setFixedSize(400, 300)
        
        layout = QFormLayout(self)
        
        self.title_input = QLineEdit()
        self.isbn_input = QLineEdit()
        self.genre_input = QLineEdit()
        self.year_input = QSpinBox()
        self.year_input.setRange(1000, 2100)
        self.year_input.setValue(2024)
        
        self.copies_input = QSpinBox()
        self.copies_input.setRange(0, 1000)
        self.copies_input.setValue(1)
        
        self.author_combo = QComboBox()
        self.load_authors()
        
        layout.addRow("Titre:", self.title_input)
        layout.addRow("Auteur:", self.author_combo)
        layout.addRow("ISBN:", self.isbn_input)
        layout.addRow("Genre:", self.genre_input)
        layout.addRow("Année:", self.year_input)
        layout.addRow("Exemplaires:", self.copies_input)
        
        btn_layout = QHBoxLayout()
        self.save_btn = QPushButton("Enregistrer")
        self.cancel_btn = QPushButton("Annuler")
        
        self.save_btn.clicked.connect(self.save_book)
        self.cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addRow(btn_layout)
        
    def load_authors(self):
        authors = self.db_manager.get_all_authors()
        self.author_combo.clear()
        for author in authors:
            self.author_combo.addItem(
                f"{author['prenom']} {author['nom']}", 
                str(author['_id'])
            )
            
    def load_data(self):
        if self.book_id:
            book = self.db_manager.get_book_by_id(self.book_id)
            if book:
                self.title_input.setText(book['titre'])
                self.isbn_input.setText(book['isbn'])
                self.genre_input.setText(book['genre'])
                self.year_input.setValue(book['annee_publication'])
                self.copies_input.setValue(book['exemplaires_disponibles'])
                
                index = self.author_combo.findData(str(book['auteur_id']))
                if index >= 0:
                    self.author_combo.setCurrentIndex(index)
            
    def save_book(self):
        if not self.title_input.text().strip():
            QMessageBox.warning(self, "Erreur", "Le titre est requis")
            return
            
        if not self.isbn_input.text().strip():
            QMessageBox.warning(self, "Erreur", "L'ISBN est requis")
            return
            
        if self.author_combo.currentIndex() == -1:
            QMessageBox.warning(self, "Erreur", "Veuillez sélectionner un auteur")
            return
            
        try:
            book_data = {
                'titre': self.title_input.text().strip(),
                'auteur_id': self.author_combo.currentData(),
                'isbn': self.isbn_input.text().strip(),
                'genre': self.genre_input.text().strip(),
                'annee_publication': self.year_input.value(),
                'exemplaires_disponibles': self.copies_input.value()
            }
            
            if self.book_id:
                self.db_manager.update_book(self.book_id, book_data)
                QMessageBox.information(self, "Succès", "Livre modifié avec succès")
            else:
                book = Book(**book_data)
                self.db_manager.create_book(book)
                QMessageBox.information(self, "Succès", "Livre ajouté avec succès")
                
            self.accept()
            
        except ValueError as e:
            QMessageBox.critical(self, "Erreur", str(e))
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur lors de la sauvegarde: {str(e)}")

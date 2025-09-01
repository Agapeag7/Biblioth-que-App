from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QComboBox, QPushButton, QMessageBox,
                             QDateEdit, QFormLayout)
from PyQt5.QtCore import QDate
from datetime import datetime, timedelta
from database.models import Loan

class LoanDialog(QDialog):
    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle("Nouvel Emprunt")
        self.setModal(True)
        self.setFixedSize(400, 300)
        
        layout = QFormLayout(self)
        
        self.book_combo = QComboBox()
        self.reader_combo = QComboBox()
        self.loan_date_input = QDateEdit()
        self.loan_date_input.setDate(QDate.currentDate())
        self.loan_date_input.setCalendarPopup(True)
        self.loan_date_input.setMaximumDate(QDate.currentDate())
        
        self.return_date_input = QDateEdit()
        self.return_date_input.setDate(QDate.currentDate().addDays(14))
        self.return_date_input.setCalendarPopup(True)
        self.return_date_input.setMinimumDate(QDate.currentDate().addDays(1))
        
        self.load_books()
        self.load_readers()
        
        layout.addRow("Livre:", self.book_combo)
        layout.addRow("Lecteur:", self.reader_combo)
        layout.addRow("Date emprunt:", self.loan_date_input)
        layout.addRow("Date retour prévue:", self.return_date_input)
        
        btn_layout = QHBoxLayout()
        self.save_btn = QPushButton("Enregistrer")
        self.cancel_btn = QPushButton("Annuler")
        
        self.save_btn.clicked.connect(self.save_loan)
        self.cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addRow(btn_layout)
        
    def load_books(self):
        books = self.db_manager.get_all_books()
        self.book_combo.clear()
        for book in books:
            if book['exemplaires_disponibles'] > 0:
                self.book_combo.addItem(book['titre'], str(book['_id']))
                
    def load_readers(self):
        readers = self.db_manager.get_all_readers()
        self.reader_combo.clear()
        for reader in readers:
            self.reader_combo.addItem(
                f"{reader['prenom']} {reader['nom']}", 
                str(reader['_id'])
            )
            
    def save_loan(self):
        if self.book_combo.currentIndex() == -1:
            QMessageBox.warning(self, "Erreur", "Veuillez sélectionner un livre")
            return
            
        if self.reader_combo.currentIndex() == -1:
            QMessageBox.warning(self, "Erreur", "Veuillez sélectionner un lecteur")
            return
            
        try:
            loan_data = {
                'livre_id': self.book_combo.currentData(),
                'lecteur_id': self.reader_combo.currentData(),
                'date_emprunt': self.loan_date_input.date().toPyDate(),
                'date_retour_prevue': self.return_date_input.date().toPyDate()
            }
            
            loan = Loan(**loan_data)
            self.db_manager.create_loan(loan)
            
            QMessageBox.information(self, "Succès", "Emprunt créé avec succès")
            self.accept()
            
        except ValueError as e:
            QMessageBox.critical(self, "Erreur", str(e))
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur lors de la création: {str(e)}")

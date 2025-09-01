from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QComboBox, QPushButton, QMessageBox,
                             QDateEdit, QFormLayout)
from PyQt5.QtCore import QDate
from datetime import datetime, date
from database.models import Author

class AuthorDialog(QDialog):
    def __init__(self, db_manager, parent=None, author_id=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.author_id = author_id
        self.init_ui()
        self.load_data()
        
    def convert_datetime_to_date(self, dt):
        if isinstance(dt, datetime):
            return dt.date()
        return dt
        
    def init_ui(self):
        self.setWindowTitle("Ajouter un Auteur" if not self.author_id else "Modifier l'Auteur")
        self.setModal(True)
        self.setFixedSize(400, 300)
        
        layout = QFormLayout(self)
        
        self.last_name_input = QLineEdit()
        self.first_name_input = QLineEdit()
        self.nationality_input = QLineEdit()
        self.birth_date_input = QDateEdit()
        self.birth_date_input.setCalendarPopup(True)
        self.birth_date_input.setDate(QDate(1980, 1, 1))
        self.birth_date_input.setMaximumDate(QDate.currentDate())
        
        layout.addRow("Nom:", self.last_name_input)
        layout.addRow("Prénom:", self.first_name_input)
        layout.addRow("Nationalité:", self.nationality_input)
        layout.addRow("Date de naissance:", self.birth_date_input)
        
        # Boutons
        btn_layout = QHBoxLayout()
        self.save_btn = QPushButton("Enregistrer")
        self.cancel_btn = QPushButton("Annuler")
        
        self.save_btn.clicked.connect(self.save_author)
        self.cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addRow(btn_layout)
        
    def load_data(self):
        if self.author_id:
            author = self.db_manager.get_author_by_id(self.author_id)
            if author:
                self.last_name_input.setText(author['nom'])
                self.first_name_input.setText(author['prenom'])
                self.nationality_input.setText(author['nationalite'])
                if author['date_naissance']:
                    birth_date = self.convert_datetime_to_date(author['date_naissance'])
                    self.birth_date_input.setDate(QDate(
                        birth_date.year,
                        birth_date.month,
                        birth_date.day
                    ))
            
    def save_author(self):
        if not self.last_name_input.text().strip():
            QMessageBox.warning(self, "Erreur", "Le nom est requis")
            return
            
        if not self.first_name_input.text().strip():
            QMessageBox.warning(self, "Erreur", "Le prénom est requis")
            return
            
        try:
            author_data = {
                'nom': self.last_name_input.text().strip(),
                'prenom': self.first_name_input.text().strip(),
                'nationalite': self.nationality_input.text().strip(),
                'date_naissance': self.birth_date_input.date().toPyDate()
            }
            
            if self.author_id:
                self.db_manager.update_author(self.author_id, author_data)
                QMessageBox.information(self, "Succès", "Auteur modifié avec succès")
            else:
                author = Author(**author_data)
                self.db_manager.create_author(author)
                QMessageBox.information(self, "Succès", "Auteur ajouté avec succès")
                
            self.accept()
            
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur lors de la sauvegarde: {str(e)}")


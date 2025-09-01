from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QComboBox, QPushButton, QMessageBox,
                             QDateEdit, QFormLayout)
from PyQt5.QtCore import QDate
from database.models import Reader

class ReaderDialog(QDialog):
    def __init__(self, db_manager, parent=None, reader_id=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.reader_id = reader_id
        self.init_ui()
        self.load_data()
        
    def init_ui(self):
        self.setWindowTitle("Ajouter un Lecteur" if not self.reader_id else "Modifier le Lecteur")
        self.setModal(True)
        self.setFixedSize(400, 400)
        
        layout = QFormLayout(self)
        
        self.last_name_input = QLineEdit()
        self.first_name_input = QLineEdit()
        self.email_input = QLineEdit()
        self.phone_input = QLineEdit()
        self.address_input = QLineEdit()
        
        layout.addRow("Nom:", self.last_name_input)
        layout.addRow("Prénom:", self.first_name_input)
        layout.addRow("Email:", self.email_input)
        layout.addRow("Téléphone:", self.phone_input)
        layout.addRow("Adresse:", self.address_input)
        
        btn_layout = QHBoxLayout()
        self.save_btn = QPushButton("Enregistrer")
        self.cancel_btn = QPushButton("Annuler")
        
        self.save_btn.clicked.connect(self.save_reader)
        self.cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addRow(btn_layout)
        
    def load_data(self):
        if self.reader_id:
            reader = self.db_manager.get_reader_by_id(self.reader_id)
            if reader:
                self.last_name_input.setText(reader['nom'])
                self.first_name_input.setText(reader['prenom'])
                self.email_input.setText(reader['email'])
                self.phone_input.setText(reader['telephone'])
                self.address_input.setText(reader['adresse'])
            
    def save_reader(self):
        if not self.last_name_input.text().strip():
            QMessageBox.warning(self, "Erreur", "Le nom est requis")
            return
            
        if not self.first_name_input.text().strip():
            QMessageBox.warning(self, "Erreur", "Le prénom est requis")
            return
            
        if not self.email_input.text().strip():
            QMessageBox.warning(self, "Erreur", "L'email est requis")
            return
            
        try:
            reader_data = {
                'nom': self.last_name_input.text().strip(),
                'prenom': self.first_name_input.text().strip(),
                'email': self.email_input.text().strip(),
                'telephone': self.phone_input.text().strip(),
                'adresse': self.address_input.text().strip()
            }
            
            if self.reader_id:
                self.db_manager.update_reader(self.reader_id, reader_data)
                QMessageBox.information(self, "Succès", "Lecteur modifié avec succès")
            else:
                reader = Reader(**reader_data)
                self.db_manager.create_reader(reader)
                QMessageBox.information(self, "Succès", "Lecteur ajouté avec succès")
                
            self.accept()
            
        except ValueError as e:
            QMessageBox.critical(self, "Erreur", str(e))
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur lors de la sauvegarde: {str(e)}")

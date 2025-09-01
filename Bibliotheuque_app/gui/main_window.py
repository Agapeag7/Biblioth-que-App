from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QTabWidget, QTableWidget, QTableWidgetItem,
                             QHeaderView, QMessageBox, QLabel, QLineEdit, 
                             QComboBox, QDateEdit, QGroupBox, QSpinBox)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont
from datetime import datetime
from database.mongodb_manager import MongoDBManager
from .book_dialog import BookDialog
from .reader_dialog import ReaderDialog
from .author_dialog import AuthorDialog
from .loan_dialog import LoanDialog

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.db_manager = MongoDBManager()
        self.init_ui()
        self.connect_db()
        
    def init_ui(self):
        self.setWindowTitle("Système de Gestion de Bibliothèque")
        self.setGeometry(100, 100, 1200, 700)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        search_group = QGroupBox("Recherche")
        search_layout = QHBoxLayout(search_group)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Rechercher livres, lecteurs...")
        self.search_input.textChanged.connect(self.search_data)
        
        self.search_combo = QComboBox()
        self.search_combo.addItems(["Tous", "Livres", "Lecteurs", "Emprunts"])
        
        search_layout.addWidget(QLabel("Type:"))
        search_layout.addWidget(self.search_combo)
        search_layout.addWidget(QLabel("Recherche:"))
        search_layout.addWidget(self.search_input)
        
        layout.addWidget(search_group)
        
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)
        
        self.dashboard_tab = QWidget()
        self.setup_dashboard_tab()
        self.tabs.addTab(self.dashboard_tab, "Tableau de Bord")
        
        self.books_tab = QWidget()
        self.setup_books_tab()
        self.tabs.addTab(self.books_tab, "Livres")
        
        self.authors_tab = QWidget()
        self.setup_authors_tab()
        self.tabs.addTab(self.authors_tab, "Auteurs")
        
        self.readers_tab = QWidget()
        self.setup_readers_tab()
        self.tabs.addTab(self.readers_tab, "Lecteurs")
        
        self.loans_tab = QWidget()
        self.setup_loans_tab()
        self.tabs.addTab(self.loans_tab, "Emprunts")
        
        self.load_data()
        
    def connect_db(self):
        if not self.db_manager.connect():
            QMessageBox.critical(self, "Erreur", "Impossible de se connecter à la base de données MongoDB.\n"
                                "Veuillez vérifier que MongoDB est installé et démarré.")
            
    def setup_dashboard_tab(self):
        layout = QVBoxLayout(self.dashboard_tab)
        
        stats_group = QGroupBox("Statistiques")
        stats_layout = QHBoxLayout(stats_group)
        
        self.total_books_label = QLabel("Livres: 0")
        self.total_readers_label = QLabel("Lecteurs: 0")
        self.active_loans_label = QLabel("Emprunts actifs: 0")
        self.available_books_label = QLabel("Livres disponibles: 0")
        
        for label in [self.total_books_label, self.total_readers_label, 
                     self.active_loans_label, self.available_books_label]:
            label.setFont(QFont("Arial", 12, QFont.Bold))
            stats_layout.addWidget(label)
        
        layout.addWidget(stats_group)
        
        overdue_group = QGroupBox("Emprunts en retard")
        overdue_layout = QVBoxLayout(overdue_group)
        
        self.overdue_table = QTableWidget()
        self.overdue_table.setColumnCount(4)
        self.overdue_table.setHorizontalHeaderLabels(["Livre", "Lecteur", "Date Retour", "Jours de retard"])
        self.overdue_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        overdue_layout.addWidget(self.overdue_table)
        layout.addWidget(overdue_group)
        
    def setup_books_tab(self):
        layout = QVBoxLayout(self.books_tab)
        
        btn_layout = QHBoxLayout()
        self.add_book_btn = QPushButton("Ajouter Livre")
        self.edit_book_btn = QPushButton("Modifier")
        self.delete_book_btn = QPushButton("Supprimer")
        self.view_book_btn = QPushButton("Détails")
        
        self.add_book_btn.clicked.connect(self.add_book)
        self.edit_book_btn.clicked.connect(self.edit_book)
        self.delete_book_btn.clicked.connect(self.delete_book)
        self.view_book_btn.clicked.connect(self.view_book_details)
        
        btn_layout.addWidget(self.add_book_btn)
        btn_layout.addWidget(self.edit_book_btn)
        btn_layout.addWidget(self.delete_book_btn)
        btn_layout.addWidget(self.view_book_btn)
        btn_layout.addStretch()
        
        layout.addLayout(btn_layout)
        
        self.books_table = QTableWidget()
        self.books_table.setColumnCount(7)
        self.books_table.setHorizontalHeaderLabels([
            "ID", "Titre", "Auteur", "ISBN", "Genre", "Année", "Exemplaires"
        ])
        self.books_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.books_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.books_table.itemSelectionChanged.connect(self.on_book_selection_changed)
        
        layout.addWidget(self.books_table)
        
    def setup_authors_tab(self):
        layout = QVBoxLayout(self.authors_tab)
        
        btn_layout = QHBoxLayout()
        self.add_author_btn = QPushButton("Ajouter Auteur")
        self.edit_author_btn = QPushButton("Modifier")
        self.delete_author_btn = QPushButton("Supprimer")
        
        self.add_author_btn.clicked.connect(self.add_author)
        self.edit_author_btn.clicked.connect(self.edit_author)
        self.delete_author_btn.clicked.connect(self.delete_author)
        
        btn_layout.addWidget(self.add_author_btn)
        btn_layout.addWidget(self.edit_author_btn)
        btn_layout.addWidget(self.delete_author_btn)
        btn_layout.addStretch()
        
        layout.addLayout(btn_layout)
        
        self.authors_table = QTableWidget()
        self.authors_table.setColumnCount(5)
        self.authors_table.setHorizontalHeaderLabels(["ID", "Nom", "Prénom", "Nationalité", "Date Naissance"])
        self.authors_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        layout.addWidget(self.authors_table)
        
    def setup_readers_tab(self):
        layout = QVBoxLayout(self.readers_tab)
        
        btn_layout = QHBoxLayout()
        self.add_reader_btn = QPushButton("Ajouter Lecteur")
        self.edit_reader_btn = QPushButton("Modifier")
        self.delete_reader_btn = QPushButton("Supprimer")
        self.view_reader_btn = QPushButton("Historique")
        
        self.add_reader_btn.clicked.connect(self.add_reader)
        self.edit_reader_btn.clicked.connect(self.edit_reader)
        self.delete_reader_btn.clicked.connect(self.delete_reader)
        self.view_reader_btn.clicked.connect(self.view_reader_history)
        
        btn_layout.addWidget(self.add_reader_btn)
        btn_layout.addWidget(self.edit_reader_btn)
        btn_layout.addWidget(self.delete_reader_btn)
        btn_layout.addWidget(self.view_reader_btn)
        btn_layout.addStretch()
        
        layout.addLayout(btn_layout)
        
        self.readers_table = QTableWidget()
        self.readers_table.setColumnCount(6)
        self.readers_table.setHorizontalHeaderLabels(["ID", "Nom", "Prénom", "Email", "Téléphone", "Date Inscription"])
        self.readers_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        layout.addWidget(self.readers_table)
        
    def setup_loans_tab(self):
        layout = QVBoxLayout(self.loans_tab)
        
        btn_layout = QHBoxLayout()
        self.add_loan_btn = QPushButton("Nouvel Emprunt")
        self.return_book_btn = QPushButton("Retourner Livre")
        self.extend_loan_btn = QPushButton("Prolonger")
        
        self.add_loan_btn.clicked.connect(self.add_loan)
        self.return_book_btn.clicked.connect(self.return_book)
        self.extend_loan_btn.clicked.connect(self.extend_loan)
        
        btn_layout.addWidget(self.add_loan_btn)
        btn_layout.addWidget(self.return_book_btn)
        btn_layout.addWidget(self.extend_loan_btn)
        btn_layout.addStretch()
        
        layout.addLayout(btn_layout)
        
        self.loans_table = QTableWidget()
        self.loans_table.setColumnCount(7)
        self.loans_table.setHorizontalHeaderLabels([
            "ID", "Livre", "Lecteur", "Date Emprunt", "Date Retour Prévue", "Date Retour", "Statut"
        ])
        self.loans_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        layout.addWidget(self.loans_table)
        
    def load_data(self):
        self.load_books()
        self.load_authors()
        self.load_readers()
        self.load_loans()
        self.load_dashboard()
        
    def load_books(self):
        try:
            books_with_authors = self.db_manager.get_books_with_authors()
            self.books_table.setRowCount(len(books_with_authors))
            
            for row, book in enumerate(books_with_authors):
                self.books_table.setItem(row, 0, QTableWidgetItem(str(book.get('_id', ''))))
                self.books_table.setItem(row, 1, QTableWidgetItem(book.get('titre', '')))
                self.books_table.setItem(row, 2, QTableWidgetItem(book.get('auteur_nom', '')))
                self.books_table.setItem(row, 3, QTableWidgetItem(book.get('isbn', '')))
                self.books_table.setItem(row, 4, QTableWidgetItem(book.get('genre', '')))
                self.books_table.setItem(row, 5, QTableWidgetItem(str(book.get('annee_publication', ''))))
                self.books_table.setItem(row, 6, QTableWidgetItem(str(book.get('exemplaires_disponibles', ''))))
                
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur lors du chargement des livres: {str(e)}")
            
    def load_authors(self):
        try:
            authors = self.db_manager.get_all_authors()
            self.authors_table.setRowCount(len(authors))
            
            for row, author in enumerate(authors):
                self.authors_table.setItem(row, 0, QTableWidgetItem(str(author['_id'])))
                self.authors_table.setItem(row, 1, QTableWidgetItem(author['nom']))
                self.authors_table.setItem(row, 2, QTableWidgetItem(author['prenom']))
                self.authors_table.setItem(row, 3, QTableWidgetItem(author['nationalite']))
                self.authors_table.setItem(row, 4, QTableWidgetItem(
                    author['date_naissance'].strftime('%Y-%m-%d') if author['date_naissance'] else ''
                ))
                
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur lors du chargement des auteurs: {str(e)}")
            
    def load_readers(self):
        try:
            readers = self.db_manager.get_all_readers()
            self.readers_table.setRowCount(len(readers))
            
            for row, reader in enumerate(readers):
                self.readers_table.setItem(row, 0, QTableWidgetItem(str(reader['_id'])))
                self.readers_table.setItem(row, 1, QTableWidgetItem(reader['nom']))
                self.readers_table.setItem(row, 2, QTableWidgetItem(reader['prenom']))
                self.readers_table.setItem(row, 3, QTableWidgetItem(reader['email']))
                self.readers_table.setItem(row, 4, QTableWidgetItem(reader['telephone']))
                self.readers_table.setItem(row, 5, QTableWidgetItem(
                    reader['date_inscription'].strftime('%Y-%m-%d') if reader['date_inscription'] else ''
                ))
                
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur lors du chargement des lecteurs: {str(e)}")
            
    def load_loans(self):
        try:
            loans = self.db_manager.get_loans_with_details()
            self.loans_table.setRowCount(len(loans))
            
            for row, loan in enumerate(loans):
                self.loans_table.setItem(row, 0, QTableWidgetItem(str(loan.get('_id', ''))))
                self.loans_table.setItem(row, 1, QTableWidgetItem(loan.get('livre_titre', '')))
                self.loans_table.setItem(row, 2, QTableWidgetItem(loan.get('lecteur_nom', '')))
                self.loans_table.setItem(row, 3, QTableWidgetItem(
                    loan['date_emprunt'].strftime('%Y-%m-%d') if loan.get('date_emprunt') else ''
                ))
                self.loans_table.setItem(row, 4, QTableWidgetItem(
                    loan['date_retour_prevue'].strftime('%Y-%m-%d') if loan.get('date_retour_prevue') else ''
                ))
                self.loans_table.setItem(row, 5, QTableWidgetItem(
                    loan['date_retour'].strftime('%Y-%m-%d') if loan.get('date_retour') else ''
                ))
                self.loans_table.setItem(row, 6, QTableWidgetItem(loan.get('statut', '')))
                
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur lors du chargement des emprunts: {str(e)}")
            
    def load_dashboard(self):
        try:
            total_books = len(self.db_manager.get_all_books())
            total_readers = len(self.db_manager.get_all_readers())
            active_loans = len(self.db_manager.get_active_loans())
            
            available_books = sum(book['exemplaires_disponibles'] for book in self.db_manager.get_all_books())
            
            self.total_books_label.setText(f"Livres: {total_books}")
            self.total_readers_label.setText(f"Lecteurs: {total_readers}")
            self.active_loans_label.setText(f"Emprunts actifs: {active_loans}")
            self.available_books_label.setText(f"Livres disponibles: {available_books}")
            
            today = datetime.now()
            overdue_loans = []
            loans = self.db_manager.get_loans_with_details()
            
            for loan in loans:
                if (loan.get('statut') == 'emprunté' and 
                    loan.get('date_retour_prevue') and 
                    loan['date_retour_prevue'] < today):
                    days_overdue = (today - loan['date_retour_prevue']).days
                    overdue_loans.append({
                        'livre': loan.get('livre_titre', ''),
                        'lecteur': loan.get('lecteur_nom', ''),
                        'date_retour': loan['date_retour_prevue'].strftime('%Y-%m-%d'),
                        'jours_retard': days_overdue
                    })
            
            self.overdue_table.setRowCount(len(overdue_loans))
            for row, loan in enumerate(overdue_loans):
                self.overdue_table.setItem(row, 0, QTableWidgetItem(loan['livre']))
                self.overdue_table.setItem(row, 1, QTableWidgetItem(loan['lecteur']))
                self.overdue_table.setItem(row, 2, QTableWidgetItem(loan['date_retour']))
                self.overdue_table.setItem(row, 3, QTableWidgetItem(str(loan['jours_retard'])))
                
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur lors du chargement du tableau de bord: {str(e)}")
    
    def search_data(self, text):
        search_type = self.search_combo.currentText()
        
        if search_type == "Livres" or search_type == "Tous":
            try:
                books = self.db_manager.search_books(text) if text else self.db_manager.get_books_with_authors()
                self.books_table.setRowCount(len(books))
                
                for row, book in enumerate(books):
                    if 'auteur_nom' in book:
                        self.books_table.setItem(row, 0, QTableWidgetItem(str(book.get('_id', ''))))
                        self.books_table.setItem(row, 1, QTableWidgetItem(book.get('titre', '')))
                        self.books_table.setItem(row, 2, QTableWidgetItem(book.get('auteur_nom', '')))
                        self.books_table.setItem(row, 3, QTableWidgetItem(book.get('isbn', '')))
                        self.books_table.setItem(row, 4, QTableWidgetItem(book.get('genre', '')))
                        self.books_table.setItem(row, 5, QTableWidgetItem(str(book.get('annee_publication', ''))))
                        self.books_table.setItem(row, 6, QTableWidgetItem(str(book.get('exemplaires_disponibles', ''))))
                    else:
                        author = self.db_manager.get_author_by_id(book['auteur_id'])
                        author_name = f"{author['prenom']} {author['nom']}" if author else "Inconnu"
                        
                        self.books_table.setItem(row, 0, QTableWidgetItem(str(book.get('_id', ''))))
                        self.books_table.setItem(row, 1, QTableWidgetItem(book.get('titre', '')))
                        self.books_table.setItem(row, 2, QTableWidgetItem(author_name))
                        self.books_table.setItem(row, 3, QTableWidgetItem(book.get('isbn', '')))
                        self.books_table.setItem(row, 4, QTableWidgetItem(book.get('genre', '')))
                        self.books_table.setItem(row, 5, QTableWidgetItem(str(book.get('annee_publication', ''))))
                        self.books_table.setItem(row, 6, QTableWidgetItem(str(book.get('exemplaires_disponibles', ''))))
            except Exception as e:
                QMessageBox.critical(self, "Erreur", f"Erreur lors de la recherche: {str(e)}")
    
    def add_book(self):
        dialog = BookDialog(self.db_manager, self)
        if dialog.exec_():
            self.load_books()
            self.load_dashboard()
            
    def edit_book(self):
        selected = self.books_table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "Avertissement", "Veuillez sélectionner un livre à modifier")
            return
            
        book_id = self.books_table.item(selected[0].row(), 0).text()
        dialog = BookDialog(self.db_manager, self, book_id)
        if dialog.exec_():
            self.load_books()
            self.load_dashboard()
            
    def delete_book(self):
        selected = self.books_table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "Avertissement", "Veuillez sélectionner un livre à supprimer")
            return
            
        book_id = self.books_table.item(selected[0].row(), 0).text()
        reply = QMessageBox.question(self, "Confirmation", 
                                   "Êtes-vous sûr de vouloir supprimer ce livre?",
                                   QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            try:
                self.db_manager.delete_book(book_id)
                self.load_books()
                self.load_dashboard()
                QMessageBox.information(self, "Succès", "Livre supprimé avec succès")
            except Exception as e:
                QMessageBox.critical(self, "Erreur", f"Erreur lors de la suppression: {str(e)}")
    
    def view_book_details(self):
        selected = self.books_table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "Avertissement", "Veuillez sélectionner un livre")
            return
            
        book_id = self.books_table.item(selected[0].row(), 0).text()
        book = self.db_manager.get_book_by_id(book_id)
        
        if book:
            details = f"""
            Titre: {book['titre']}
            ISBN: {book['isbn']}
            Genre: {book['genre']}
            Année: {book['annee_publication']}
            Exemplaires disponibles: {book['exemplaires_disponibles']}
            """
            QMessageBox.information(self, "Détails du Livre", details)
    
    def add_author(self):
        dialog = AuthorDialog(self.db_manager, self)
        if dialog.exec_():
            self.load_authors()
            
    def edit_author(self):
        selected = self.authors_table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "Avertissement", "Veuillez sélectionner un auteur à modifier")
            return
            
        author_id = self.authors_table.item(selected[0].row(), 0).text()
        dialog = AuthorDialog(self.db_manager, self, author_id)
        if dialog.exec_():
            self.load_authors()
            
    def delete_author(self):
        selected = self.authors_table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "Avertissement", "Veuillez sélectionner un auteur à supprimer")
            return
            
        author_id = self.authors_table.item(selected[0].row(), 0).text()
        reply = QMessageBox.question(self, "Confirmation", 
                                   "Êtes-vous sûr de vouloir supprimer cet auteur?",
                                   QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            try:
                self.db_manager.delete_author(author_id)
                self.load_authors()
                QMessageBox.information(self, "Succès", "Auteur supprimé avec succès")
            except Exception as e:
                QMessageBox.critical(self, "Erreur", f"Erreur lors de la suppression: {str(e)}")
    
    def add_reader(self):
        dialog = ReaderDialog(self.db_manager, self)
        if dialog.exec_():
            self.load_readers()
            self.load_dashboard()
            
    def edit_reader(self):
        selected = self.readers_table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "Avertissement", "Veuillez sélectionner un lecteur à modifier")
            return
            
        reader_id = self.readers_table.item(selected[0].row(), 0).text()
        dialog = ReaderDialog(self.db_manager, self, reader_id)
        if dialog.exec_():
            self.load_readers()
            self.load_dashboard()
            
    def delete_reader(self):
        selected = self.readers_table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "Avertissement", "Veuillez sélectionner un lecteur à supprimer")
            return
            
        reader_id = self.readers_table.item(selected[0].row(), 0).text()
        reply = QMessageBox.question(self, "Confirmation", 
                                   "Êtes-vous sûr de vouloir supprimer ce lecteur?",
                                   QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            try:
                self.db_manager.delete_reader(reader_id)
                self.load_readers()
                self.load_dashboard()
                QMessageBox.information(self, "Succès", "Lecteur supprimé avec succès")
            except Exception as e:
                QMessageBox.critical(self, "Erreur", f"Erreur lors de la suppression: {str(e)}")
    
    def view_reader_history(self):
        selected = self.readers_table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "Avertissement", "Veuillez sélectionner un lecteur")
            return
            
        reader_id = self.readers_table.item(selected[0].row(), 0).text()
        loans = self.db_manager.get_reader_loans(reader_id)
        
        history = "Historique des emprunts:\n\n"
        for loan in loans:
            book = self.db_manager.get_book_by_id(loan['livre_id'])
            history += f"- {book['titre']} ({loan['date_emprunt'].strftime('%Y-%m-%d')} - {loan.get('date_retour', 'En cours')})\n"
        
        QMessageBox.information(self, "Historique du Lecteur", history)
    
    def add_loan(self):
        dialog = LoanDialog(self.db_manager, self)
        if dialog.exec_():
            self.load_loans()
            self.load_books()
            self.load_dashboard()
            
    def return_book(self):
        selected = self.loans_table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "Avertissement", "Veuillez sélectionner un emprunt à retourner")
            return
            
        loan_id = self.loans_table.item(selected[0].row(), 0).text()
        try:
            self.db_manager.return_book(loan_id)
            self.load_loans()
            self.load_books()
            self.load_dashboard()
            QMessageBox.information(self, "Succès", "Livre retourné avec succès")
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur lors du retour: {str(e)}")
    
    def extend_loan(self):
        selected = self.loans_table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "Avertissement", "Veuillez sélectionner un emprunt à prolonger")
            return
            
        loan_id = self.loans_table.item(selected[0].row(), 0).text()
        loan = self.db_manager.get_loan_by_id(loan_id)
        
        if loan and loan['statut'] == 'emprunté':
            from datetime import timedelta
            new_date = loan['date_retour_prevue'] + timedelta(days=7)
            
            try:
                self.db_manager.update_loan(loan_id, {'date_retour_prevue': new_date})
                self.load_loans()
                QMessageBox.information(self, "Succès", f"Emprunt prolongé jusqu'au {new_date.strftime('%Y-%m-%d')}")
            except Exception as e:
                QMessageBox.critical(self, "Erreur", f"Erreur lors de la prolongation: {str(e)}")
        else:
            QMessageBox.warning(self, "Avertissement", "Seuls les emprunts actifs peuvent être prolongés")
    
    def on_book_selection_changed(self):
        selected = self.books_table.selectedItems()
        has_selection = len(selected) > 0
        
        self.edit_book_btn.setEnabled(has_selection)
        self.delete_book_btn.setEnabled(has_selection)
        self.view_book_btn.setEnabled(has_selection)
    
    def closeEvent(self, event):
        self.db_manager.disconnect()
        event.accept()

     

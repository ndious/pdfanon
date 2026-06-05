#!/usr/bin/env python3
"""
AnonDiag - Application d'anonymisation de PDF de diagnostic immobilier
"""
import sys
from pathlib import Path

from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QVBoxLayout,
    QHBoxLayout,
    QWidget,
    QPushButton,
    QLabel,
    QTextEdit,
    QLineEdit,
    QFileDialog,
    QMessageBox,
    QProgressBar,
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal

import fitz  # PyMuPDF


class AnonymizeWorker(QThread):
    """Thread pour effectuer l'anonymisation en arrière-plan."""
    
    progress_signal = pyqtSignal(int)
    finished_signal = pyqtSignal(bool, str)
    
    def __init__(self, input_path: str, output_path: str, terms: list[str], replacement: str):
        super().__init__()
        self.input_path = input_path
        self.output_path = output_path
        self.terms = terms
        self.replacement = replacement
    
    def run(self):
        try:
            doc = fitz.open(self.input_path)
            total_pages = len(doc)
            
            for i, page in enumerate(doc):
                # Trouver toutes les occurrences de chaque terme
                matches = []  # Liste de (rect, term)
                for term in self.terms:
                    if term and term.strip():
                        try:
                            rectangles = page.search_for(term)
                            for rect in rectangles:
                                matches.append((rect, term))
                        except:
                            pass

                # Stocker les correspondances avant modification
                stored_matches = list(matches)

                # Ajouter des annotations de redaction pour chaque occurrence
                for rect, _ in stored_matches:
                    page.add_redact_annot(rect)
                
                # Appliquer les redactions (supprime le texte)
                if stored_matches:
                    page.apply_redactions()
                
                # Insérer le texte de remplacement (aligné sur la ligne de base)
                for rect, term in stored_matches:
                    fontsize = rect.height - 4
                    if fontsize < 6:
                        fontsize = 6
                    # Remplacer chaque caractère par *
                    replacement_text = "*" * len(term)
                    page.insert_text(
                        (rect.x0 + 1, rect.y1 - 2),
                        replacement_text,
                        fontsize=fontsize,
                        fontname="helv",
                        color=(0, 0, 0)
                    )
                
                # Émettre la progression
                progress = int(((i + 1) / total_pages) * 100)
                self.progress_signal.emit(progress)

            doc.save(self.output_path)
            doc.close()
            self.finished_signal.emit(True, "")
            
        except Exception as e:
            import traceback
            error_msg = f"{e}\n{traceback.format_exc()}"
            self.finished_signal.emit(False, error_msg)


class PDFAnonymizer:
    """Gère l'anonymisation des fichiers PDF."""

    @staticmethod
    def anonymize(input_path: str, output_path: str, terms: list[str], replacement: str) -> bool:
        """
        Anonymise un PDF en remplaçant tous les termes par le masque.
        Recherche insensible à la casse.

        Args:
            input_path: Chemin du PDF d'entrée
            output_path: Chemin du PDF de sortie
            terms: Liste des termes à anonymiser
            replacement: Texte de remplacement

        Returns:
            True si succès, False sinon
        """
        try:
            doc = fitz.open(input_path)

            for page in doc:
                # Trouver toutes les occurrences de chaque terme
                matches = []  # Liste de (rect, term)
                for term in terms:
                    if term and term.strip():
                        try:
                            rectangles = page.search_for(term)
                            for rect in rectangles:
                                matches.append((rect, term))
                        except:
                            pass

                # Stocker les correspondances avant modification
                stored_matches = list(matches)

                # Ajouter des annotations de redaction pour chaque occurrence
                for rect, _ in stored_matches:
                    page.add_redact_annot(rect)
                
                # Appliquer les redactions (supprime le texte)
                if stored_matches:
                    page.apply_redactions()
                
                # Insérer le texte de remplacement (aligné sur la ligne de base)
                for rect, term in stored_matches:
                    fontsize = rect.height - 4
                    if fontsize < 6:
                        fontsize = 6
                    # Remplacer chaque caractère par *
                    replacement_text = "*" * len(term)
                    page.insert_text(
                        (rect.x0 + 1, rect.y1 - 2),
                        replacement_text,
                        fontsize=fontsize,
                        fontname="helv",
                        color=(0, 0, 0)
                    )

            doc.save(output_path)
            doc.close()
            return True

        except Exception as e:
            print(f"Erreur lors de l'anonymisation: {e}")
            import traceback
            traceback.print_exc()
            return False


class MainWindow(QMainWindow):
    """Fenêtre principale de l'application."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("AnonDiag - Anonymisation de PDF")
        self.setMinimumSize(600, 400)

        self.input_path = ""
        self.output_path = ""
        self.worker = None

        self._init_ui()

    def _init_ui(self):
        """Initialise l'interface utilisateur."""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Section: Sélection du PDF
        pdf_group = QVBoxLayout()
        pdf_group.setSpacing(10)

        self.pdf_label = QLabel("Aucun fichier PDF sélectionné")
        self.pdf_label.setWordWrap(True)
        self.pdf_label.setStyleSheet("color: #666;")

        browse_btn = QPushButton("Sélectionner un PDF...")
        browse_btn.clicked.connect(self._browse_pdf)

        pdf_group.addWidget(QLabel("<b>1. Sélectionnez le PDF à anonymiser</b>"))
        pdf_group.addWidget(self.pdf_label)
        pdf_group.addWidget(browse_btn)

        # Section: Termes à anonymiser
        terms_group = QVBoxLayout()
        terms_group.setSpacing(10)

        self.terms_edit = QTextEdit()
        self.terms_edit.setPlaceholderText(
            "Entrez les informations à supprimer, une par ligne:\n"
            "- Nom du diagnostiqueur\n"
            "- Adresse du bien\n"
            "- Numéro de téléphone\n"
            "- etc."
        )
        self.terms_edit.setAcceptRichText(False)

        terms_group.addWidget(QLabel("<b>2. Informations à anonymiser</b>"))
        terms_group.addWidget(self.terms_edit)

        # Section: Texte de remplacement
        replacement_group = QHBoxLayout()
        replacement_group.setSpacing(10)

        self.replacement_edit = QLineEdit("[ANONYME]")
        self.replacement_edit.setPlaceholderText("Texte de remplacement")

        replacement_group.addWidget(QLabel("Remplacer par:"))
        replacement_group.addWidget(self.replacement_edit, stretch=1)

        # Section: Action et statut
        action_group = QVBoxLayout()
        action_group.setSpacing(10)

        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setRange(0, 100)

        self.status_label = QLabel("")
        self.status_label.setWordWrap(True)
        self.status_label.setStyleSheet("color: #333;")

        anonymize_btn = QPushButton("Anonymiser et enregistrer...")
        anonymize_btn.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; padding: 8px; }\n"
                                    "QPushButton:disabled { background-color: #cccccc; }")
        anonymize_btn.clicked.connect(self._anonymize)
        anonymize_btn.setEnabled(False)
        self.anonymize_btn = anonymize_btn

        action_group.addWidget(anonymize_btn)
        action_group.addWidget(self.progress_bar)
        action_group.addWidget(self.status_label)

        # Assemblage
        layout.addLayout(pdf_group)
        layout.addLayout(terms_group)
        layout.addLayout(replacement_group)
        layout.addLayout(action_group)
        layout.addStretch()

    def _browse_pdf(self):
        """Ouvre un dialogue pour sélectionner un PDF."""
        file_dialog = QFileDialog()
        file_dialog.setNameFilter("Fichiers PDF (*.pdf)")
        file_dialog.setFileMode(QFileDialog.FileMode.ExistingFile)

        if file_dialog.exec() == QFileDialog.DialogCode.Accepted:
            selected_file = file_dialog.selectedFiles()[0]
            self.input_path = selected_file
            self.pdf_label.setText(f"<b>Fichier:</b> {Path(selected_file).name}")
            self.pdf_label.setStyleSheet("color: #333;")
            self.anonymize_btn.setEnabled(True)
            self.status_label.setText("")

    def _anonymize(self):
        """Lance le processus d'anonymisation."""
        if not self.input_path:
            QMessageBox.warning(self, "Erreur", "Aucun fichier PDF sélectionné.")
            return

        terms_text = self.terms_edit.toPlainText()
        terms = [t.strip() for t in terms_text.split("\n") if t.strip()]

        if not terms:
            QMessageBox.warning(self, "Erreur", "Aucun terme à anonymiser spécifié.")
            return

        replacement = self.replacement_edit.text()
        if not replacement:
            replacement = "[ANONYME]"

        # Demander où enregistrer
        file_dialog = QFileDialog()
        file_dialog.setNameFilter("Fichiers PDF (*.pdf)")
        file_dialog.setFileMode(QFileDialog.FileMode.AnyFile)
        file_dialog.setAcceptMode(QFileDialog.AcceptMode.AcceptSave)
        file_dialog.setDefaultSuffix("pdf")

        default_output = Path(self.input_path).stem + "_anonymise.pdf"
        file_dialog.selectFile(str(default_output))

        if file_dialog.exec() != QFileDialog.DialogCode.Accepted:
            return

        output_path = file_dialog.selectedFiles()[0]

        # Confirmer si le fichier de sortie existe déjà
        if Path(output_path).exists():
            reply = QMessageBox.question(
                self,
                "Fichier existent",
                f"Le fichier {Path(output_path).name} existe déjà. Écraser ?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if reply == QMessageBox.StandardButton.No:
                return

        # Lancer l'anonymisation dans un thread
        self.anonymize_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.status_label.setText("Anonymisation en cours...")
        self.status_label.setStyleSheet("color: #0066cc;")
        
        # Créer et démarrer le worker
        self.worker = AnonymizeWorker(self.input_path, output_path, terms, replacement)
        self.worker.progress_signal.connect(self._update_progress)
        self.worker.finished_signal.connect(self._on_anonymize_finished)
        self.worker.start()

    def _update_progress(self, value: int):
        """Met à jour la barre de progression."""
        self.progress_bar.setValue(value)

    def _on_anonymize_finished(self, success: bool, error_msg: str):
        """Callback appelé lorsque l'anonymisation est terminée."""
        self.anonymize_btn.setEnabled(True)
        self.progress_bar.setVisible(False)
        
        if success:
            self.status_label.setText(
                f"Anonymisation terminée !\n"
                f"Fichier enregistré: {Path(self.worker.output_path).name}"
            )
            self.status_label.setStyleSheet("color: #2e7d32;")
        else:
            self.status_label.setText(
                f"Erreur lors de l'anonymisation:\n{error_msg}"
            )
            self.status_label.setStyleSheet("color: #c62828;")
        
        self.worker = None


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

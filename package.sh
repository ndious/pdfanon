#!/bin/bash
# Script de packaging pour AnonDiag

# Pour macOS
python3 -m PyInstaller --windowed --onefile --name AnonDiag --clean main.py

# Pour Windows (à exécuter sur Windows)
# pyinstaller --windowed --onefile --name AnonDiag --clean main.py

echo "Packaging terminé. Les exécutables se trouvent dans le dossier dist/"

# AnonDiag - Anonymisation de PDF de diagnostic immobilier

Application desktop simple pour anonymiser les informations sensibles dans les PDF de diagnostics immobiliers.

## Fonctionnalités

- Sélection d'un fichier PDF
- Saisie des informations à anonymiser (une par ligne)
- Chaque terme est remplacé par `*` (un caractère par caractère, espaces inclus)
- Conservation de la mise en page, des images et de la structure du PDF
- Recherche insensible à la casse
- Barre de progression pour les PDF multi-pages
- Fonctionne hors ligne

## Prérequis

- Python 3.10 ou supérieur
- pip

## Installation et exécution

### Depuis les sources (CLI)

```bash
# Cloner le dépôt
git clone https://github.com/ndious/anon.git
cd anon

# Créer un environnement virtuel (recommandé)
python -m venv venv
source venv/bin/activate  # Linux/macOS
# ou
venv\Scripts\activate  # Windows

# Installer les dépendances
pip install -r requirements.txt

# Lancer l'application
python main.py
```

### Exécution directe (sans environnement virtuel)

```bash
pip install PyQt6 pymupdf
python main.py
```

## Packaging pour distribution

### macOS

```bash
# Installer PyInstaller
pip install pyinstaller

# Générer l'exécutable
pyinstaller --windowed --onefile --name AnonDiag --icon=icon.svg main.py

# L'exécutable sera dans dist/AnonDiag
```

### Windows

```cmd
rem Installer PyInstaller
pip install pyinstaller

rem Générer l'exécutable
pyinstaller --windowed --onefile --name AnonDiag --icon=icon.svg main.py

rem L'exécutable sera dans dist/AnonDiag.exe
```

### Avec une icône personnalisée

Le fichier `icon.svg` est fourni. PyInstaller le convertira automatiquement au format nécessaire.

## GitHub Actions

Le dépôt inclut un workflow GitHub Actions (`build.yml`) qui génère automatiquement l'exécutable Windows à chaque push sur `main`.

Les artefacts sont disponibles dans l'onglet **Actions** > **Build Windows Executable** > **Artifacts**.

## Utilisation

1. Cliquez sur **"Sélectionner un PDF..."** pour choisir votre fichier
2. Dans la zone de texte, entrez les informations à anonymiser, une par ligne :
   ```
   Jean Dupont
   123 rue de Paris
   0123456789
   jean.dupont@email.com
   ```
3. Cliquez sur **"Anonymiser et enregistrer..."** pour choisir l'emplacement du fichier de sortie
4. Le fichier anonymisé sera généré avec toutes les occurrences remplacées par `*`

## Exemple

**Avant anonymisation :**
```
Diagnostic immobilier par Jean Dupont
Adresse: 123 rue de Paris
Tél: 01 23 45 67 89
```

**Après anonymisation :**
```
Diagnostic immobilier par ************
Adresse: *****************
Tél: ************
```

## Limitations

- La recherche est basée sur du texte, les informations dans des images ne seront pas anonymisées
- Le texte est remplacé caractère par caractère, la mise en page est conservée

## Contributions

Les contributions sont les bienvenues ! Ouvrez un pull request ou signalez un bug.

## Licence

MIT

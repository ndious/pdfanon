# AnonDiag - Anonymisation de PDF de diagnostic immobilier

Application desktop simple pour anonymiser les informations sensibles dans les PDF de diagnostics immobiliers.

## Fonctionnalités

- Sélection d'un fichier PDF
- Saisie des informations à anonymiser (une par ligne)
- Choix du texte de remplacement (par défaut: `[ANONYME]`)
- Génération d'un nouveau PDF avec les informations masquées
- Recherche insensible à la casse
- Barre de progression pour les PDF multi-pages

## Prérequis

- Python 3.10 ou supérieur
- macOS ou Windows

## Installation

### Depuis les sources

```bash
# Cloner le projet
git clone https://github.com/ndious/anon.git
cd anon

# Installer les dépendances
pip install -r requirements.txt

# Lancer l'application
python main.py
```

### Utilisation de l'exécutable (après packaging)

1. Télécharger l'exécutable depuis le dossier `dist/`
2. Double-cliquer sur `AnonDiag` (macOS) ou `AnonDiag.exe` (Windows)

## Packaging

Pour créer un exécutable autonome :

### macOS

```bash
./package.sh
```

Ou manuellement :
```bash
python3 -m PyInstaller --windowed --onefile --name AnonDiag --clean main.py
```

### Windows

```cmd
pyinstaller --windowed --onefile --name AnonDiag --clean main.py
```

L'exécutable sera généré dans le dossier `dist/`.

## Utilisation

1. Cliquez sur "Sélectionner un PDF..." pour choisir votre fichier
2. Dans la zone de texte, entrez les informations à anonymiser, une par ligne :
   - Nom du diagnostiqueur
   - Adresse du bien
   - Numéro de téléphone
   - Email
   - etc.
3. Modifiez éventuellement le texte de remplacement (par défaut: `[ANONYME]`)
4. Cliquez sur "Anonymiser et enregistrer..." pour choisir l'emplacement du fichier de sortie
5. Le fichier anonymisé sera généré avec toutes les occurrences remplacées

## Limitations

- L'application recrée le PDF avec le texte modifié, ce qui peut altérer légèrement la mise en page originale
- Les images et éléments graphiques ne sont pas conservés dans la version actuelle
- La recherche est basée sur du texte, les informations dans des images ne seront pas anonymisées

## Contributions

Les contributions sont les bienvenues ! Ouvrez un pull request ou signalez un bug.

## Licence

MIT

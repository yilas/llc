# LLC : Luxembourg Learning Centre

Script permettant de valider l'accès à un box déjà réservé via Affluences.

## Installation

```bash
git clone https://github.com/yilas/llc.git "$HOME/llc"
cd "$HOME/llc"
python3 -m venv .venv
.venv/bin/python -m pip install requests
```

## Exécution manuelle

```bash
EMAIL=foo@example.com VALIDATIONCODE=code MAX_DELAY=0 "$HOME/llc/.venv/bin/python" "$HOME/llc/validate_box.py"
```

Remplacer l'adresse et le code par ceux de la réservation.
`MAX_DELAY=0` désactive le délai aléatoire (0 à 59 secondes par défaut).

## Exécution différée avec at

Installation sous Debian / Ubuntu :

```bash
sudo apt install at
sudo systemctl enable --now atd
```

### Demain à 09h00

```bash
echo 'EMAIL=foo@example.com VALIDATIONCODE=code MAX_DELAY=0 "$HOME/llc/.venv/bin/python" "$HOME/llc/validate_box.py"' | at 09:00 tomorrow
```

### À une date précise

```bash
echo 'EMAIL=foo@example.com VALIDATIONCODE=code MAX_DELAY=0 "$HOME/llc/.venv/bin/python" "$HOME/llc/validate_box.py"' | at -t 202612150900
```

Adapter la date (format AAAAMMJJhhmm) et respecter la fenêtre de validation autorisée par le LLC ainsi que ses règles de présence. La machine doit être allumée et son fuseau horaire correctement configuré.

### Gestion des tâches

```bash
atq       # Lister les tâches
at -c 42  # Afficher la tâche 42
atrm 42   # Annuler la tâche 42
```

Remplacer 42 par le numéro de la tâche.

**Attention :** les identifiants saisis directement peuvent apparaître dans l'historique du shell et le contenu du job `at`. Ne pas partager ces informations.

## Codes de retour

- 0 : réponse HTTP 2xx (vérifier la confirmation effective auprès d'Affluences).
- 1 : erreur HTTP ou réseau.
- 2 : configuration invalide.

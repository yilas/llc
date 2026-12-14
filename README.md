# llc : Luxembourg Learning Centre

Script permettant de valider l'accès à un box déjà réservé via Affluences, avec le code de validation associé.

## Installation (Linux)

Sur Debian / Ubuntu :

```bash
sudo apt install git python3 python3-venv at
sudo systemctl enable --now atd

git clone https://github.com/yilas/llc.git "$HOME/llc"
cd "$HOME/llc"
python3 -m venv .venv
.venv/bin/python -m pip install requests
```

Sur Fedora / RHEL, installer les paquets équivalents avec `dnf` et activer également `atd`.

## Configuration

| Variable | Description |
| --- | --- |
| `EMAIL` | Adresse utilisée pour la réservation (obligatoire). |
| `VALIDATIONCODE` | Code de validation de la réservation (obligatoire). |
| `MAX_DELAY` | Délai aléatoire maximal en secondes (59 par défaut, 0 pour le désactiver). |

Créer un fichier local privé pour éviter de mettre le code dans l'historique du shell ou dans Git :

```bash
mkdir -p "$HOME/.config/llc"
chmod 700 "$HOME/.config/llc"
(umask 077; touch "$HOME/.config/llc/reservation.env")
chmod 600 "$HOME/.config/llc/reservation.env"
nano "$HOME/.config/llc/reservation.env"
```

Contenu du fichier (valeurs fictives à remplacer, syntaxe shell) :

```bash
export EMAIL='foo@example.com'
export VALIDATIONCODE='EXAMPLE_CODE'
export MAX_DELAY=0
```

Ne jamais versionner ce fichier. Le fichier étant chargé par le shell, n'y placer que du contenu de confiance. Pour une autre réservation, utiliser un fichier distinct.

## Exécution manuelle

```bash
(
  . "$HOME/.config/llc/reservation.env"
  "$HOME/llc/.venv/bin/python" "$HOME/llc/validate_box.py"
)
echo "Exit code: $?"
```

| Code de sortie | Signification |
| --- | --- |
| 0 | Réponse HTTP 2xx (la validation métier reste à vérifier). |
| 1 | Erreur HTTP ou réseau. |
| 2 | Configuration invalide. |

## Exécution différée avec at

`at` programme une exécution unique. Le service `atd` doit être actif et la machine doit être allumée à l'heure prévue. Vérifier le fuseau horaire local avec `timedatectl`.

Ne programmer la validation que pour sa propre réservation, dans la fenêtre autorisée par le LLC et conformément à ses règles de présence. Le script ne réserve pas de box.

### Exemple : demain à 09h00

```bash
mkdir -p "$HOME/.local/state/llc"
chmod 700 "$HOME/.local/state/llc"

at 09:00 tomorrow <<'EOF'
umask 077
(
  . "$HOME/.config/llc/reservation.env" || exit 2
  "$HOME/llc/.venv/bin/python" "$HOME/llc/validate_box.py"
  rc=$?
  printf '%s exit_code=%s\n' "$(date -Is)" "$rc"
  exit "$rc"
) >> "$HOME/.local/state/llc/validate_box.log" 2>&1
EOF
```

Le heredoc entre apostrophes empêche l'expansion des variables lors de la programmation. Les chemins absolus via `$HOME` évitent de dépendre du répertoire courant ou de l'activation du venv.

Le fichier de configuration est lu au moment de l'exécution : ne pas le modifier entre la programmation et l'exécution, sauf intention explicite. Ne pas exporter de véritables codes dans le shell qui soumet le job : `at` peut enregistrer son environnement.

### Autres horaires

Remplacer uniquement la première ligne `at ... <<'EOF'` de l'exemple précédent :

| Horaire | Commande |
| --- | --- |
| Dans 5 minutes | `at now + 5 minutes` |
| Demain à 13h00 | `at 13:00 tomorrow` |
| Date précise (exemple : 15 décembre 2026 à 09h00) | `at -t 202612150900` |

Adapter la date à une réservation réelle et future. Avec `MAX_DELAY=0`, le script n'ajoute pas d'attente aléatoire ; `at` ne garantit toutefois pas une exécution à la seconde près.

### Gestion des tâches

```bash
atq                 # Liste des tâches en attente
at -c 42            # Affiche le contenu de la tâche 42
atrm 42             # Annule la tâche 42
systemctl status atd
tail -n 50 "$HOME/.local/state/llc/validate_box.log"
```

Remplacer 42 par l'identifiant affiché par `atq`. La sortie de `at -c` peut contenir des variables d'environnement privées : ne pas la partager.

Une tâche absente de `atq` n'est pas nécessairement réussie. Consulter le journal et vérifier la confirmation Affluences. En cas de timeout, vérifier l'état de la réservation avant toute nouvelle tentative.

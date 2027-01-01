# Supervision sur sept jours

Sur la page État du thème Pulse, choisir 15 min, 1 h, 6 h, 24 h ou 7 jours.
Le survol affiche les mesures au même instant sur les six graphiques.
L’heure affichée est celle du navigateur. Les vues longues présentent des
moyennes qui peuvent atténuer les pics. Les cartes de synthèse et les détails
suivent toujours l’actualisation native de la page.

## Installation

Reconstruire le firmware avec le paquet alt-f-utils et le répertoire customroot
de cette branche. Le thème seul (pulse.zip) conserve les deux courbes de
session sur Alt-F 1.0. Le CGI, common.sh et status.cgi doivent être mis à jour
ensemble. Après démarrage, vérifier en tant que root avec
`/etc/init.d/S79monitor status` puis `/usr/sbin/altf-monitor --json 900`.
Attendre au moins deux relevés pour obtenir les débits.

## Collecte

Le service lit les compteurs toutes les 30 secondes, même navigateur fermé.
Il suit le CPU, la RAM, les températures du système et des deux disques,
le ventilateur, le trafic de eth0 et les lectures et écritures cumulées de
sda et sdb. Une écriture RAID 1 peut donc être comptée sur chaque disque.
Les températures SMART sont interrogées toutes les cinq minutes avec
`smartctl -n standby`. Une valeur indisponible est représentée par null.

Le fichier circulaire privé `/tmp/altf-monitor-v1` exige tmpfs.
Ses 20 160 entrées de 44 octets occupent 887 040 octets hors processus
et métadonnées. Le noyau peut utiliser le swap. L’historique disparaît au
redémarrage. Le CGI limite la réponse à 482 points et vérifie la session
sans prolonger sa durée de vie.

## Vérifications

Depuis la racine du dépôt sous Linux, dans un répertoire de travail de confiance

```sh
gcc -std=gnu99 -D_GNU_SOURCE -Wall -Wextra -Werror -Os scripts/test-monitor.c -o test-monitor
python3 scripts/test-monitor.py ./test-monitor
bash scripts/test-monitor-cgi.sh
python3 scripts/pulse-preview.py
```

Ouvrir Alt-F-Supervision.html pour explorer les données simulées.
Ajouter `#test` à son URL pour vérifier les périodes et le curseur.
Le titre de l’onglet doit devenir MONITOR-PASS.

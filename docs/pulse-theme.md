# Alt-F Pulse — thème E

Pulse est le thème par défaut de cette branche. Le lien default.thm pointe
vers pulse.thm qui réutilise dull.thm. Pour restaurer le thème classique,
sélectionner dull dans System → Utilities → Theme.

Les sources du thème sont maintenues dans Alt-F-Pulse. Pour mettre à jour
la copie embarquée depuis deux dépôts voisins, lancer depuis Alt-F
`python3 ../Alt-F-Pulse/build.py --sync .` puis vérifier les modifications
avec `git diff`. La compilation du firmware reste autonome.

## Préparation

Depuis la racine du dépôt, avec Python 3 et Node.js pour la vérification JS :

```sh
node --check customroot/usr/www/scripts/pulse/pulse.js
python3 scripts/pulse-preview.py
python3 -m zipfile -t pulse.zip
```

Le script remplace `Alt-F-Pulse.html` et `pulse.zip` dans le répertoire courant.
L'aperçu autonome simule les mesures et neutralise les liens. Le fragment
`#test` lance les contrôles du menu, des palettes, des tuiles, des courbes et
du débordement horizontal. Après trois secondes, vérifier le titre de la page
(`HOME-PASS` ou `HOME-FAIL`). Ce test ne couvre pas les cadres du NAS.

## Essai sur Alt-F

L'archive contient uniquement le descripteur du thème et ses deux ressources.
L'importateur du dépôt exige une couche Alt-F active sur disque. Vérifier la
présence de cette fonction et du thème classique sur la version installée avant
tout essai. Dans System → Utilities → Theme, importer le ZIP puis choisir pulse si le thème est absent du firmware.
Revenir à dull dans le même sélecteur pour restaurer l'apparence classique.
Conserver une session de secours pendant les premiers essais.

Vérifier sur le matériel les menus latéral et supérieur, les raccourcis, la
connexion, les formulaires et les avertissements. La traduction couvre le menu
et une partie des pages d’administration. Les sections CGI complètes suivent
les tuiles dans des panneaux dépliables. Les alertes générales restent visibles.

Le sélecteur Langue / Language propose Automatique, Français et English.
Le mode automatique suit la langue principale du navigateur (français ou,
par défaut, anglais). La préférence est enregistrée dans le navigateur.
Le bouton Aide du tableau de bord ouvre un guide bilingue. Dans les cadres
standard du NAS, le menu applique aussi la palette aux pages statiques
`*_hlp.html`. La documentation anglaise de la page d’état reste consultable
sous le guide. Une aide statique ouverte directement hors des cadres conserve
son apparence d’origine. Les boîtes de dialogue natives du navigateur restent
inchangées.

Sur les pages de services, les libellés de statut changent sans modifier les
valeurs des boutons CGI. Sur les longues listes de paquets, la recherche
locale filtre les lignes et conserve les sélections cochées à l’écran.

Avec le collecteur installé, voir [Supervision sur sept jours](monitor.md).
Sans collecteur, les deux graphiques utilisent les actualisations natives de la page d'état.
Dans ce cas, l'historique reste en mémoire dans l'onglet pendant une heure au maximum et
disparaît au changement de page. Le volume affiché est md1 si présent, sinon
le premier volume monté doté d'une jauge. La préférence clair/sombre est
enregistrée dans le navigateur.

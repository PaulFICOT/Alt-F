# Alt-F Home — thème E

Le thème facultatif `home.thm` réutilise `dull.thm` pour les infobulles et les
raccourcis. Le thème par défaut et les scripts CGI restent inchangés.

## Préparation

Depuis la racine du dépôt, avec Python 3 et Node.js pour la vérification JS :

```sh
node --check customroot/usr/www/scripts/home/home.js
python3 scripts/home-preview.py
python3 -m zipfile -t home.zip
```

Le script remplace `Alt-F-Home.html` et `home.zip` dans le répertoire courant.
L'aperçu autonome simule les mesures et neutralise les liens. Le fragment
`#test` lance les contrôles du menu, des palettes, des tuiles, des courbes et
du débordement horizontal. Après trois secondes, vérifier le titre de la page
(`HOME-PASS` ou `HOME-FAIL`). Ce test ne couvre pas les cadres du NAS.

## Essai sur Alt-F

L'archive contient uniquement le descripteur du thème et ses deux ressources.
L'importateur du dépôt exige une couche Alt-F active sur disque. Vérifier la
présence de cette fonction et du thème classique sur la version installée avant
tout essai. Dans System → Utilities → Theme, importer le ZIP puis choisir home.
Revenir à dull dans le même sélecteur pour restaurer l'apparence classique.
Conserver une session de secours pendant les premiers essais.

Vérifier sur le matériel les menus latéral et supérieur, les raccourcis, la
connexion, les formulaires et les avertissements. La traduction couvre le menu
et une partie des pages d’administration. Les sections CGI complètes suivent
les tuiles dans des panneaux dépliables. Les alertes générales restent visibles.

Le bouton Aide du tableau de bord ouvre un guide français. Dans les cadres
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
L'historique reste en mémoire dans l'onglet pendant une heure au maximum et
disparaît au changement de page. Le volume affiché est md1 si présent, sinon
le premier volume monté doté d'une jauge. La préférence clair/sombre est
enregistrée dans le navigateur.

# Projet ERP vélos

Projet d'examen : mise en place d'Odoo Community pour une chaîne de 10 magasins de vélos.

## État du projet

Le dépôt cible **Odoo Community 19.0**, comme les exercices techniques du cours. `velo_base` reste un module vide. `velo_location` constitue un premier parcours interne de location, à tester dans une instance Odoo 19 avant toute démonstration.

| Chemin | Rôle |
| --- | --- |
| `addons/velo_base/` | Point de départ des futurs développements Odoo |
| `addons/velo_location/` | Réservation d'un vélo sérialisé et contrôle après retour |
| `docs/cadrage.md` | Réponses client, périmètre et décisions encore ouvertes |
| `docs/gap_analysis.md` | Première matrice de couverture, flux et questions à valider avec le client |
| `docs/repartition_equipe.md` | Responsabilités, interfaces et livrables des trois membres du groupe |
| `docs/recette_location.md` | Scénarios de vérification du premier module |

## Démarrer en local (Windows et Docker Desktop)

1. Ouvrir Docker Desktop et attendre que le moteur soit démarré.
2. Dans PowerShell, se placer dans ce dépôt sur la branche `main`, puis lancer :

   ```powershell
   docker compose up -d
   docker compose ps
   ```

3. Ouvrir [http://localhost:8070](http://localhost:8070). À la première ouverture, créer la base `erp_velos`. Odoo affiche un mot de passe maître généré : garder la valeur préremplie et la conserver pour les futures opérations sur les bases. Choisir ensuite un identifiant et un mot de passe distincts pour l'administrateur de la base.
4. Dans **Applications**, chercher **Vélos — location (prototype)** et l'installer. Si le module n'apparaît pas, activer le mode développeur puis mettre à jour la liste des applications.
5. Dans les utilisateurs Odoo, attribuer les groupes **Location vélos / Vendeur** et **Location vélos / Technicien**. Un gestionnaire de Stock peut renseigner l'usage **Location** sur la fiche d'un numéro de série.

Pour lire les journaux : `docker compose logs -f odoo`. Pour arrêter sans effacer les données : `docker compose down`.

Le fichier `compose.yaml` sert au développement local : la base PostgreSQL et les fichiers Odoo sont conservés dans des volumes Docker. Le port local utilisé est `8070` pour éviter de gêner une autre instance Odoo sur `8069`.

## Pour travailler en groupe

1. Cloner ce dépôt.
2. Ajouter le dossier `addons` au chemin des modules personnalisés de votre instance Odoo 19.
3. Installer **Vélos — location (prototype)**. Le module installe aussi Stock, sa dépendance standard.
4. Créer une branche pour chaque changement et proposer une pull request pour que les autres membres puissent le relire.

## Ce que couvre le prototype

Un gestionnaire de stock marque un numéro de série comme vélo destiné à la location. Un vendeur crée une réservation pour ce vélo et une période précise. Le module refuse deux réservations confirmées qui se chevauchent. Après le retour, le vélo reste bloqué jusqu'à la validation d'un contrôle par un technicien. Les rôles vendeur et technicien sont définis dans le module.

Ce parcours **ne réserve pas encore les quantités de stock**, ne bloque pas une vente POS, et ne crée ni facture ni caution. Il n'est pas encore connecté au site web. Il ne faut donc pas l'utiliser comme preuve de disponibilité réelle ou de comptabilisation.

## Prochaines étapes du cours

- Réaliser la GAP analysis avec le client : distinguer la configuration standard d'Odoo des développements à valider.
- Décrire le flux choisi pour la démonstration, de l'achat au montage puis à la vente ou à la location et à la comptabilisation.
- Ajouter uniquement les modules et la configuration nécessaires aux besoins validés.
- Documenter les choix et les manipulations que chaque membre du groupe devra expliquer à l'examen.

# Projet ERP vélos

Projet d'examen : mise en place d'Odoo Community pour une chaîne de 10 magasins de vélos.

## État du projet

Le dépôt cible **Odoo Community 19.0**, comme les exercices techniques du cours. `velo_base` reste un module vide. `velo_location` constitue un premier parcours interne de location, à tester dans une instance Odoo 19 avant toute démonstration.

| Chemin | Rôle |
| --- | --- |
| `addons/velo_base/` | Point de départ des futurs développements Odoo |
| `addons/velo_location/` | Réservation d'un vélo sérialisé et contrôle après retour |
| `docs/cadrage.md` | Réponses client, périmètre et décisions encore ouvertes |
| `docs/recette_location.md` | Scénarios de vérification du premier module |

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

# Rapport d'implémentation — projet ERP vélos

## Objectif

Ce dépôt fournit une installation Odoo Community 19.0 pour une chaîne de magasins de vélos. Le développement ajouté au projet couvre la location au comptoir et sur le site, le suivi d'un vélo sérialisé, le contrôle au retour, l'entretien et la facturation.

## Ce qui a été fait dans le code

- `velo_base` fournit le module de base du projet.
- `velo_location` ajoute les modèles de location, les tarifs par magasin, les rapports et les extensions des produits, numéros de série et mouvements de stock.
- Les contrôles empêchent les doubles réservations, vérifient le magasin et la disponibilité du numéro de série, puis bloquent un nouveau départ pendant un entretien.
- Le parcours de location conserve le prix confirmé, la caution, les notes de départ et de retour, l'historique des contrôles et les dégâts.
- Le parcours web `/location-velos` partage les mêmes règles et disponibilités que le comptoir.
- La facturation crée une facture de location et ajoute une ligne de dégâts quand cela est nécessaire.
- Les vues, groupes de sécurité, droits d'accès, règles multi-sociétés et feuilles de style sont inclus dans le module.
- Les tests `test_rental.py` et `test_website.py` couvrent les règles métier et le parcours web.

## Addons et dépendances Odoo

Le module principal dépend de `stock`, `website` et `account`. L'installation doit donc activer Inventaire, Site Web et Facturation. Les données XML et CSV sont chargées depuis `security/` et `views/` dans l'ordre défini par `addons/velo_location/__manifest__.py`.

Les rôles ajoutés sont `Location vélos / Vendeur` et `Location vélos / Technicien`. Le gestionnaire de stock conserve la responsabilité des numéros de série et de leur usage Location.

## Configuration et données de démonstration

1. Démarrer PostgreSQL et Odoo avec `docker compose up -d`.
2. Créer ou ouvrir la base `erp_velos` sur le port local `8070`.
3. Installer l'application **Location de vélos** depuis Applications.
4. Configurer un site Web, un journal de ventes, un magasin et des produits de service pour la location et les dégâts.
5. Attribuer les groupes Vendeur et Technicien aux utilisateurs concernés.
6. Exécuter `scripts/prepare_rental_demo.py` depuis un shell Odoo après la mise à jour du module. Le script crée le magasin pilote, les tarifs 25 €/jour, 100 €/semaine, 300 €/30 jours, la caution de 100 €, les services de facturation, deux vélos sérialisés, des locations de démonstration et leurs factures.
7. Vérifier le catalogue sur `/location-velos` et les locations dans **Location vélos → Locations**.

## Vérifications réalisées

- Inspection des manifestes, modèles, vues, droits et scripts.
- Vérification que le dépôt est propre avant les changements.
- Vérification de la présence des deux suites de tests Odoo.
- Vérification de la configuration Docker et du port local `8070`.

## Vérifications à exécuter avec Docker Desktop

```powershell
docker compose config
docker compose up -d
docker compose ps
docker compose exec odoo odoo --stop-after-init -d erp_velos -u velo_location --test-enable --log-level=test
```

Ces commandes mettent à jour le module, exécutent les tests Odoo et permettent de confirmer le démarrage de la base dans l'environnement Docker de démonstration.

## Limite connue

Le lien automatique de satisfaction créé dans l'instance Odoo utilisée hier retourne actuellement une erreur d'accès au sondage, alors que le sondage et ses invitations existent. Cela reste séparé du fonctionnement du module de location, du stock et de la facturation.


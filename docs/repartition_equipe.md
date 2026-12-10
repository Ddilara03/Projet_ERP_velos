# Répartition du projet — équipe de 3

**Version de travail.** Remplacer « Membre 2 » et « Membre 3 » par leurs prénoms après accord du groupe. La répartition s'appuie sur le [cadrage client](cadrage.md), la [GAP analysis](gap_analysis.md) et le prototype déjà commencé par Dilara. Elle attribue un responsable à chaque besoin ; elle ne signifie pas que les développements proposés sont déjà validés par le professeur.

## Point de départ commun

- **Dilara** a commencé `velo_location` : numéro de série, réservation d'un vélo précis, refus des périodes qui se chevauchent, départ/retour, contrôle obligatoire et rôles vendeur/technicien. Ce module n'est pas encore relié au stock réel, au site, au POS ou à la facturation.
- Le client a confirmé : une société, dix magasins, un entrepôt central, un numéro de série par vélo, un parc de location distinct de la vente avec changement d'usage possible, et un contrôle après chaque location.
- Le groupe doit livrer **la GAP analysis**, **une démonstration Odoo de bout en bout** et **une documentation technique et utilisateur**. Chaque membre doit comprendre les choix et le code de l'ensemble, même si les tâches sont réparties.

## Responsabilités principales

| Personne | Périmètre principal | Besoins couverts | Démonstration dont elle est responsable |
| --- | --- | --- | --- |
| **1. Dilara — Location** | Réservation, départ, retour, contrôle, tarifs et caution selon validation client. Pilote du module `velo_location`. | D1 à D5 ; enquête après entretien (partie de E4) ; droits vendeur/technicien pour la location (partie de T2). | Réserver `VELO-001`, montrer un conflit de dates, remettre le vélo, enregistrer le retour, contrôler, puis expliquer ce qui manque encore au stock et à la facture. |
| **2. Membre 2 — Achats, stock et atelier** | Produits, numéros de série, entrepôt central, magasins, achats, réapprovisionnement, montage, réparations et recrutement. | B1 à B3, C1 et C2, F1 ; droits magasinier/technicien (partie de T2). | Acheter des pièces, les réceptionner, monter un vélo avec une nomenclature, lui attribuer un numéro de série, le transférer au magasin et montrer une réparation. |
| **3. Membre 3 — Ventes et relation client** | POS, site et boutique, devis B2B, prix/TVA, facturation, CRM, événements et e-mailing. Étudie leasing et VIP. | A1 à A5, E1 à E3, enquête après vente (partie de E4), T1 et T3 ; droits vendeur/comptable (partie de T2). | Vendre le vélo ou un accessoire par un canal choisi, montrer un devis B2B, une facture et un exemple de prix TTC/HT ; présenter le catalogue web et le CRM. |

Le nombre de lignes diffère : **Dilara porte le développement sur mesure le plus important**, la personne 2 porte le flux physique et ses nombreux réglages, et la personne 3 porte plusieurs applications standard à configurer. Leasing, VIP, campagnes, événements et RH commencent par une **étude/mini-configuration**, avec une démonstration plus complète seulement si le temps et la validation client le permettent. Cette priorisation n'efface aucun besoin de la GAP analysis.

## Tâches concrètes pour chaque personne

### 1. Dilara — poursuivre la location

1. Expliquer le code actuel de `velo_location` : modèle de location, états, contrôle de dates, accès et vues. Nettoyer les données de test ou créer une base de démonstration distincte.
2. Mettre à jour la recette avec des cas **avant départ**, **chevauchement**, **retour à contrôler**, **défaut/entretien** et **vélo déjà vendu/transféré**. Le dernier cas révèle actuellement un écart.
3. Avec la personne 2, définir comment une réservation sera liée au numéro de série **et à son magasin**, et comment bloquer vente/transfert pendant une location. C'est la proposition **DEV-01**, à coder uniquement si acceptée.
4. Préparer avec la personne 3 l'interface d'une réservation web (**DEV-02**) et la liaison prix/caution/facture (**DEV-03**) si ces développements sont acceptés.
5. Rédiger le guide utilisateur « créer une location → départ → retour → contrôle » et la partie technique de son module.

### 2. Membre 2 — construire le flux physique

1. Configurer d'abord **un entrepôt central et un magasin pilote**, puis reproduire et vérifier la configuration pour les dix magasins. Montrer les quantités par magasin et la traçabilité du numéro de série.
2. Créer un jeu de données fictif : fournisseur, cadre, roues, freins, vélo fini, accessoire vendu séparément et vélo destiné à la location.
3. Essayer Achats → réception, une règle de réapprovisionnement, une nomenclature et un ordre de fabrication. Noter les écrans et réglages réellement disponibles dans Community.
4. Essayer Réparations sur un vélo sérialisé et décider, avec Dilara, comment relier réparation et retour de location (**DEV-04** si le standard ne suffit pas).
5. Configurer un recrutement fictif (poste et étapes), sans utiliser de vraies candidatures ; documenter les droits RH.
6. Rédiger le guide « acheter → monter → transférer → réparer » et la configuration des magasins, produits et numéros de série.

### 3. Membre 3 — construire le flux commercial

1. Essayer Ventes, Point de vente, Site web/eCommerce et Facturation dans **l'instance Community utilisée par le groupe**. Configurer une caisse pilote, puis préparer les dix caisses avec la personne 2. Noter les fonctions absentes ou marquées « Upgrade ».
2. Configurer un devis B2B et une vente B2C de démonstration ; vérifier prix HT/TTC, taxes, position fiscale, facture et ce qui est réellement comptabilisé. Faire valider les cas fiscaux ; ne pas inventer d'exonération.
3. Publier un petit catalogue avec un vélo et un accessoire ; essayer livraison, retrait et disponibilité du magasin pilote. Coordonner avec la personne 2 la source du stock.
4. Créer une opportunité CRM, un événement fictif et une campagne e-mail **sans destinataires réels** ; essayer un sondage après vente. Documenter les droits d'accès aux clients.
5. Étudier le leasing B2B et la règle VIP « plus de 3 000 € → 1 % » : proposer des scénarios chiffrés et les questions ouvertes. Ne développer **DEV-05** qu'après validation de l'assiette du seuil.
6. Rédiger le guide « devis/vente → livraison ou retrait → facture » et les réglages commerciaux.

## Interfaces à décider ensemble

| Sujet | Responsables | Décision attendue avant de coder |
| --- | --- | --- |
| Numéro de série, magasin et disponibilité | Dilara + Membre 2 | Quel emplacement indique qu'un vélo est louable ? Quand le stock change-t-il au départ et au retour ? |
| Vente ou transfert d'un vélo réservé | Dilara + Membres 2 et 3 | Quelle action doit être bloquée et quel message l'utilisateur voit-il ? |
| Réservation en ligne d'un vélo précis | Dilara + Membre 3 | Le client voit-il le numéro de série et peut-il choisir le magasin ? |
| Tarifs, caution, dégâts et facture | Dilara + Membre 3 | Prix, calcul de durée, TVA, encaissement et remboursement validés par le professeur. |
| Réparation après retour | Dilara + Membre 2 | Réutilisation de Réparations et condition de retour à la disponibilité. |
| Droits et données personnelles | Tous | Matrice vendeur, technicien, magasinier, comptable, RH, directeur ; visibilité par magasin. |

## Livrables et contrôle croisé

| Moment | Dilara | Membre 2 | Membre 3 | Contrôle en groupe |
| --- | --- | --- | --- | --- |
| **Maintenant** | Recette de location et liste des écarts. | Essai achat/stock/montage sur un magasin pilote. | Essai devis/vente/facture et vérification Community. | Mettre à jour ensemble la matrice GAP avec captures et résultat de chaque essai. |
| **Rencontre client ou validation des réponses déjà reçues** | Présenter DEV-01 à DEV-03 et les règles de location encore floues. | Présenter magasins, assemblage et DEV-04. | Présenter canaux de vente, fiscalité, leasing et DEV-05. | Consigner **accepté / refusé / à préciser** pour chaque développement. |
| **Après validation** | Développer et tester les éléments de location acceptés. | Terminer le flux stock/atelier et les liaisons acceptées. | Terminer vente/web/facture et les liaisons acceptées. | Tester un flux complet sans manipulation manuelle cachée. |
| **Avant l'examen** | Guide location et explication du code. | Guide configuration et stock/atelier. | Guide vente/fiscalité et parcours client. | Faire **trois répétitions** : chacun explique aussi un module qu'il n'a pas réalisé. |

Une tâche est finie quand elle a : **(1)** un exemple reproductible dans Odoo Community, **(2)** une capture ou une preuve de l'essai, **(3)** une courte explication dans `docs/`, **(4)** un contrôle par un autre membre. Une application simplement installée n'est pas une preuve de couverture du besoin.

## Collaboration Git

- Garder `main` comme version commune démontrable. Chacun travaille sur une branche pour ses changements, puis fait relire avant fusion sur `main` ; ainsi le résultat est visible à tous.
- Éviter de modifier simultanément le même fichier. Pour les intégrations, convenir ensemble des champs et actions avant de coder.
- Après une fusion, chacun met à jour sa copie locale avec `git pull --ff-only origin main` et vérifie que son Odoo local utilise bien **ce dossier** de modules.

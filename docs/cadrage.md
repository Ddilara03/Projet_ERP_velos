# Cadrage initial du projet

Ce document reprend les réponses de la première discussion client et les schémas fournis. Les points indiqués « proposé » sont des choix de conception à faire valider, et non des exigences confirmées.

## Confirmé par le client

- Une seule société exploite 10 magasins et un entrepôt central. Les achats de vélos arrivent d'abord à l'entrepôt.
- Chaque vélo physique possède un numéro de série. Un vélo est destiné soit à la vente, soit à la location ; un changement d'usage est possible. Des vélos d'occasion sont vendus.
- Le client choisit un vélo précis pour la location. Après chaque retour, un contrôle est obligatoire avant sa remise en disponibilité.
- Les accessoires peuvent être vendus séparément. Le site ne présente qu'une partie du catalogue, avec livraison ou retrait en magasin.
- Les vélos passent par les achats et l'entrepôt central avant d'être distribués aux magasins. Les vélos assemblés peuvent utiliser des pièces différentes, sans être fabriqués sur mesure pour un client. Des clients B2B peuvent être à l'étranger.
- L'état des vélos d'occasion doit être visible. Les tailles et autres critères doivent rester configurables. Une suggestion d'accessoires sur la boutique en ligne est demandée.
- Les notes d'entretien client indiquent 10 comptables, 1 responsable RH et 200 vendeurs parmi 300 collaborateurs ; le reste (89 par différence) travaille en atelier. Ces effectifs ne suffisent pas à définir les comptes et droits Odoo.
- Le client souhaite suivre la disponibilité et le taux d'occupation des vélos de location, avec un tableau de bord.
- Un client dépassant 3 000 € d'achats devient VIP et bénéficie d'une remise de 1 %.
- Les ventes se répartissent approximativement entre magasin (40 %), B2B (35 %), commerce en ligne (20 %) et location (5 %). La priorité de développement est la location sur Odoo Community.

## Premier découpage proposé

| Besoin | Point de départ | État |
| --- | --- | --- |
| Produits et numéros de série | Produits et Stock Odoo ; `stock.lot` pour l'unité physique | Module `velo_location` : usage du vélo et contrôle du numéro de série |
| Achat central et transfert magasin | Achats, Stock, entrepôts et emplacements | Configuration à réaliser et tester |
| Vente POS, devis B2B, commerce en ligne | Modules Community à examiner sur l'instance de cours | GAP analysis et configuration à réaliser |
| Réservation d'un vélo précis | Numéro de série, stock par magasin, page Site Web et module `velo_location` | Même calendrier au comptoir et en ligne. Testé au magasin pilote. |
| Retour et contrôle obligatoire | Module `velo_location` | Constats de départ et de retour, blocage jusqu'au contrôle et historique des décisions. |
| Tarifs, caution, dégâts et factures | Grille sur mesure, références de caution et facture standard Odoo | Parcours prêt à démontrer avec les règles d'exemple. Modalités commerciales et traitement final à valider. |
| VIP et remise de 1 % | Règle à préciser avant automatisation | Hors de ce premier parcours |

## Questions à faire valider

1. Quelle assiette compte pour le seuil VIP : HT ou TTC ? Les avoirs, achats B2B et locations comptent-ils ?
2. Quels sont les tarifs jour, semaine et mois, la caution, les retards, les annulations et la facturation des dégâts ?
3. Qui autorise le passage d'un vélo de location à la vente et comment son prix est-il fixé ?
4. Une location peut-elle contenir plusieurs vélos ? Le retour peut-il se faire dans un autre magasin ?
5. Qui valide les transferts, les corrections de stock et les remboursements ? Un vendeur voit-il les ventes des autres magasins ?
6. Quel flux de facturation et quelles règles fiscales seront montrés pour les clients B2B étrangers ?
7. Quels produits du catalogue seront publiés sur le site et comment les accessoires y seront-ils suggérés ? La taille sera-t-elle un attribut de variante ou un filtre sans variante ?
8. Quelle formule définit le taux d'occupation, sur quelle période et à quel niveau (vélo, magasin, réseau) ?
9. Quels droits précis auront les différents types de vendeurs, les techniciens, les comptables, la RH et la direction ? Tous les 300 collaborateurs auront-ils un compte Odoo actif ?

## Limites techniques actuelles

La location vérifie le stock du magasin, bloque les sorties incompatibles lors de leur validation dans Inventaire et sérialise les opérations sur le numéro de série. La réservation n'effectue pas de transfert et la caution est suivie par références de réception et de restitution. Le périmètre de déploiement, les règles commerciales et le traitement comptable définitif de la caution restent à valider. Voir le [guide de location](recette_location.md).

Les dix points de vente et la centrale sont une exigence de l'énoncé. Le magasin pilote est le jeu de données utilisé pour éprouver ce parcours. L'extension du réseau dépend des magasins et des stocks que l'équipe configure dans Inventaire. La boutique de vente et les commandes eCommerce appartiennent au volet A. La page de réservation reste rattachée au volet D.

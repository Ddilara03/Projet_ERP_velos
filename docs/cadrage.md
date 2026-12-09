# Cadrage initial du projet

Ce document reprend les réponses de la première discussion client et les schémas fournis. Les points indiqués « proposé » sont des choix de conception à faire valider, et non des exigences confirmées.

## Confirmé par le client

- Une seule société exploite 10 magasins et un entrepôt central. Les achats de vélos arrivent d'abord à l'entrepôt.
- Chaque vélo physique possède un numéro de série. Un vélo est destiné soit à la vente, soit à la location ; un changement d'usage est possible. Des vélos d'occasion sont vendus.
- Le client choisit un vélo précis pour la location. Après chaque retour, un contrôle est obligatoire avant sa remise en disponibilité.
- Les accessoires peuvent être vendus séparément. Le site ne présente qu'une partie du catalogue, avec livraison ou retrait en magasin.
- Un client dépassant 3 000 € d'achats devient VIP et bénéficie d'une remise de 1 %.
- Les ventes se répartissent approximativement entre magasin (40 %), B2B (35 %), commerce en ligne (20 %) et location (5 %). La priorité de développement est la location sur Odoo Community.

## Premier découpage proposé

| Besoin | Point de départ | État |
| --- | --- | --- |
| Produits et numéros de série | Produits et Stock Odoo ; `stock.lot` pour l'unité physique | Module `velo_location` : usage du vélo et contrôle du numéro de série |
| Achat central et transfert magasin | Achats, Stock, entrepôts et emplacements | Configuration à réaliser et tester |
| Vente POS, devis B2B, commerce en ligne | Modules Community à examiner sur l'instance de cours | GAP analysis et configuration à réaliser |
| Réservation d'un vélo précis | Module `velo_location` | Premier parcours interne, sans mouvement de stock |
| Retour et contrôle obligatoire | Module `velo_location` | Premier parcours interne |
| Tarifs, caution, dégâts, factures | À décider avec le client puis relier à la facturation | Hors de ce premier parcours |
| VIP et remise de 1 % | Règle à préciser avant automatisation | Hors de ce premier parcours |

## Questions à faire valider

1. Quelle assiette compte pour le seuil VIP : HT ou TTC ? Les avoirs, achats B2B et locations comptent-ils ?
2. Quels sont les tarifs jour, semaine et mois, la caution, les retards, les annulations et la facturation des dégâts ?
3. Qui autorise le passage d'un vélo de location à la vente et comment son prix est-il fixé ?
4. Une location peut-elle contenir plusieurs vélos ? Le retour peut-il se faire dans un autre magasin ?
5. Qui valide les transferts, les corrections de stock et les remboursements ? Un vendeur voit-il les ventes des autres magasins ?
6. Quel flux de facturation et quelles règles fiscales seront montrés pour les clients B2B étrangers ?

## Limites techniques actuelles

Le module de location ne déplace ni ne réserve les stocks Odoo. Une vente ou un transfert standard peut donc encore utiliser un vélo réservé. Le contrôle de chevauchement est fait dans l'ORM, sans verrou de concurrence entre deux transactions simultanées. Ces deux points doivent être résolus avant une utilisation réelle et avant d'ouvrir la réservation au site web.

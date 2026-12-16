# Ventes et relation client

Ce document présente la partie ventes, facturation et marketing du projet. Il contient :

1. [L'analyse des besoins (GAP)](#1-analyse-des-besoins-gap)
2. [La configuration](#2-configuration)
3. [Le guide d'utilisation](#3-guide-dutilisation)
4. [Les tests](#4-tests)
5. [Ce qu'il reste à faire](#5-ce-quil-reste-à-faire)

Pour cette partie, on n'a pas écrit de code. Odoo sait déjà faire les ventes, la caisse et les factures, donc on a installé les applications et fait les réglages.

## 1. Analyse des besoins (GAP)

### Ce qu'Odoo Community fait déjà

| Besoin du client | Application | État |
| --- | --- | --- |
| Vendre en magasin | Point de Vente | Testé, 3 caisses sur 10 |
| Vendre en ligne | Site Web et eCommerce | Testé avec le retrait en magasin |
| Faire des devis aux entreprises | Ventes et Facturation | Testé jusqu'au paiement |
| Prix HT pour les entreprises, TTC pour les particuliers | Ventes et Site Web | Testé |
| TVA pour un client étranger | Facturation | Testé sur un devis |
| Suivre les clients intéressés | CRM | Testé |
| Organiser des événements | Événements | Testé |
| Envoyer des promotions | E-mail Marketing | Brouillon créé, rien envoyé |
| Demander l'avis des clients | Sondages | Créé, envoi automatique pas fait |

### Ce qu'Odoo ne fait pas tout seul

**La remise VIP.** Le client veut donner 1 % de remise aux personnes qui ont acheté pour plus de 3 000 €. Odoo peut faire une remise, mais il ne compte pas tout seul tous les achats d'une personne. Avant de le faire, il faut demander au client :

- Les 3 000 €, c'est avec ou sans la TVA ?
- C'est en une seule commande, ou tous les achats ensemble ?

**Le leasing.** Une entreprise veut payer un vélo chaque mois, puis l'acheter à la fin si elle veut. Odoo Community n'a pas d'application pour ça. Avant de le faire, il faut demander au client :

- Ça dure combien de temps ?
- Quel est le prix par mois ?
- Quel est le prix pour garder le vélo à la fin ?

## 2. Configuration

### Applications à installer

Ventes, Inventaire, Facturation, Point de Vente, CRM, eCommerce, Événements, E-mail Marketing et Sondages.

La base doit être créée avec **la Belgique** comme pays. Comme ça, Odoo met la TVA belge tout seul.

### Produits

| Produit | Prix HT | Prix TTC |
| --- | --- | --- |
| Vélo de ville | 1 000 € | 1 210 € |
| Casque vélo | 50 € | 60,50 € |

Réglages sur la fiche du produit :

- **Suivre l'inventaire** : pour que le stock diminue après une vente.
- **Point de Vente** : pour voir le produit dans la caisse.
- **Est publié** (onglet Ventes) : pour voir le produit sur le site.
- **Produits accessoires** (onglet Ventes) : on a mis le casque, pour le proposer avec le vélo.

### Site web

Dans **Paramètres > Site Web** :

- **Toutes taxes comprises** : le site affiche les prix TTC.
- **Click & Collect** : le client peut choisir le retrait en magasin.

## 3. Guide d'utilisation

### Vendre à une entreprise

1. Dans **Ventes**, cliquer sur **Nouveau**. Choisir le client et ajouter le vélo.
2. Cliquer sur **Confirmer**. Le devis devient une commande.
3. Cliquer sur **Livraison**, puis **Valider**. Le stock diminue.
4. Cliquer sur **Créer une facture**, puis **Créer brouillon** et **Confirmer**.
5. Cliquer sur **Payer**, puis **Créer un paiement**.

La facture est maintenant marquée « Payé ».

<img src="images/facture_payee.png" width="420" alt="Facture payée">

### Vendre en magasin

1. Dans **Point de Vente**, cliquer sur **Ouvrir la caisse**.
2. Cliquer sur le vélo. Le prix TTC s'affiche.
3. Cliquer sur **Paiement**, choisir **Carte**, puis **Valider**.
4. À la fin de la journée, cliquer sur **Fermer la caisse** dans le menu.

<img src="images/caisse.png" width="380" alt="Caisse avec un vélo">

### Vendre sur le site

1. Le client ouvre la boutique et ajoute le vélo au panier.
2. Le site lui propose le casque.
3. Il clique sur **Payer** et choisit **Retrait en magasin**.
4. Il confirme la commande.

La commande arrive toute seule dans **Ventes**. Personne ne doit la recopier.

<img src="images/panier_site.png" width="420" alt="Panier avec le casque proposé">

### Vendre à une entreprise étrangère

Quand le client est une entreprise d'un autre pays de l'UE avec un numéro de TVA, Odoo met la TVA à 0 %. Le vélo coûte alors 1 000 € et pas 1 210 €. C'est l'entreprise qui déclare la TVA dans son pays.

Dans Odoo, ce réglage s'appelle une **position fiscale**.

### Voir toutes les ventes

Les ventes aux entreprises et les commandes du site sont dans la même liste. En bleu, c'est encore un devis. En vert, le client a accepté.

<img src="images/liste_ventes.png" width="480" alt="Liste des ventes">

### Suivre les clients

- **CRM** : on note les clients intéressés et on déplace leur carte quand la vente avance.
- **Événements** : on crée une journée d'essai et on inscrit les participants.
- **E-mail Marketing** : on prépare une promotion pour une liste de clients.
- **Sondages** : on demande au client s'il est satisfait de son achat.

<img src="images/evenement.png" width="480" alt="Événement avec deux participants">

### Voir les statistiques

1. Dans **Ventes**, cliquer sur **Analyse**, puis **Ventes**.
2. Regrouper par **Produit** pour voir ce qui se vend le mieux.

Pour comparer les magasins, aller dans **Point de Vente > Analyse** et regrouper par **Point de Vente**.

<img src="images/graphique_produits.png" width="640" alt="Ventes par produit">

### Donner les factures au comptable

1. Dans **Facturation**, ouvrir les factures clients.
2. Filtrer par **Date de facturation** et choisir le mois.
3. Cocher les factures, puis cliquer sur **Actions > Exporter**.

On obtient un fichier Excel.

## 4. Tests

| Test | Résultat |
| --- | --- |
| Vente à une entreprise | La facture est payée et le stock diminue à la livraison |
| Vente en caisse | Le client paie 1 210 € et le stock diminue |
| Commande sur le site | 1 270,50 € avec le casque, la commande arrive dans Ventes |
| Devis pour une entreprise française | TVA à 0 %, total de 1 000 € |
| Événement | 2 participants inscrits |
| Export des factures de décembre | Fichier Excel avec 2 factures |

Le stock est le même pour la caisse, le site et les ventes aux entreprises. Ça évite de vendre deux fois le même vélo.

## 5. Ce qu'il reste à faire

- Créer les 7 autres caisses.
- Avoir un stock par magasin, avec la partie stock.
- Tester la livraison à domicile avec une commande.
- Envoyer le sondage automatiquement après une vente.
- Relier la facture et la caution des locations, avec la partie location.
- Valider les règles du VIP et du leasing avec le client.

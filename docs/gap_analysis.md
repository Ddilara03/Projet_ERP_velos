# GAP analysis initiale — chaîne de magasins de vélos

**Version de travail : 10 décembre 2026.** Cible : **Odoo Community 19.0**, une société, un entrepôt central et dix magasins. Ce document prépare la première rencontre client. Il sépare les besoins, les possibilités d'Odoo, ce qui existe dans notre dépôt et les décisions encore ouvertes. Une fonction décrite dans la documentation Odoo n'est pas considérée comme démontrée tant qu'elle n'a pas été essayée dans **notre instance Community**.

## 1. Comment lire la matrice

- **Standard à configurer** : commencer par une application et ses réglages Odoo ; produire un essai et une capture d'écran.
- **Prototype réalisé** : code présent dans `addons/velo_location`, testé manuellement sur le parcours interne, sans intégration complète.
- **Écart à étudier** : le besoin précis n'est pas couvert par le parcours actuel ; proposer une configuration, une adaptation ou un développement au client, puis attendre sa validation.
- **À vérifier** : disponibilité ou comportement exact à constater dans Odoo Community 19.0, notamment pour la comptabilité et certaines automatisations.

Les réponses client déjà recueillies sont résumées dans [le cadrage](cadrage.md). Les exigences initiales restent le cahier des charges du cours. Le lien vers [l'atelier GAP analysis](https://helb2026.odoo.com/#/gap-analysis) doit être relu par le groupe : son contenu n'a pas pu être consulté pour cette version.

## 2. Flux à présenter au client

### Flux 1 — Acheter, assembler, transférer, vendre

```mermaid
flowchart LR
    A[Achats : demande de prix et commande fournisseur] --> B[Stock : réception des pièces à l'entrepôt central]
    B --> C[Fabrication : nomenclature et ordre de montage]
    C --> D[Stock : numéro de série du vélo assemblé]
    D --> E[Stock : transfert vers un magasin]
    E --> F{Canal de vente}
    F --> G[Point de vente : vente B2C]
    F --> H[Ventes : devis et commande B2B]
    F --> I[eCommerce : commande en ligne]
    G --> J[Facturation : facture ou écriture à vérifier]
    H --> J
    I --> J
```

**Preuve à construire dans Odoo :** un produit « pièce », une nomenclature de vélo, un achat, une réception, un ordre de fabrication, un numéro de série du vélo fini, un transfert et une vente avec facture. Commencer avec l'entrepôt central et **un** magasin de démonstration ; documenter ensuite le paramétrage nécessaire pour les dix magasins. Les numéros de série et les règles de réapprovisionnement sont prévus dans les fonctions Stock d'Odoo 19 [S1][S2] ; les nomenclatures et ordres de fabrication sont décrits dans [S3].

### Flux 2 — Louer un vélo précis

```mermaid
flowchart LR
    A[Client : demande en magasin ou sur le site] --> B[Choisir un numéro de série et un magasin]
    B --> C[Réserver une période]
    C --> D[Départ : état du vélo]
    D --> E[Retour : état du vélo]
    E --> F{Contrôle technicien}
    F -->|Conforme| G[Vélo de nouveau disponible]
    F -->|Défaut| H[Entretien ou réparation]
    H --> F
    C --> I[Tarif et caution à enregistrer au départ]
    G --> J[Restitution de caution et facture avec dégâts éventuels]
```

Le module `velo_location` utilise une configuration et un stock par magasin. Le comptoir et la page Web partagent le même contrôle de réservation. Les sorties incompatibles sont bloquées à la validation dans Inventaire. Le [guide et la recette](recette_location.md) indiquent les tests et les règles appliquées pour la démonstration.

### Flux 3 — Réserver/acheter sur le site et retirer en magasin

```mermaid
flowchart LR
    A[eCommerce : catalogue publié] --> B[Choix livraison ou retrait]
    B --> C[Stock : disponibilité du magasin]
    C --> D[Commande client]
    D --> E[Préparation et remise du vélo ou accessoire]
    E --> F[Facturation]
```

Le retrait en magasin et l'affichage du stock par entrepôt figurent dans la documentation eCommerce [S4][S5]. **À essayer dans notre instance :** le stock d'un magasin, la rupture, le retrait et la prévention d'une double vente. Cette fonction standard concerne la **vente** ; elle ne démontre pas la réservation d'un numéro de série pour une **location**.

## 3. Matrice de couverture provisoire

| ID | Besoin du client | Point de départ dans Odoo Community 19 | Écart ou essai nécessaire | Proposition à valider |
| --- | --- | --- | --- | --- |
| A1 | Caisse dans 10 magasins | **Standard à configurer** : Point de vente, une configuration par magasin à essayer. | Vérifier le stock et les droits de chaque caisse. | Démontrer une caisse avant duplication. |
| A2 | Site vitrine et boutique en ligne | **Standard à configurer** : Site web et eCommerce [S4][S5]. | Publier une partie du catalogue ; vérifier livraison, retrait et suggestion d'accessoires. | Choisir les produits visibles en ligne et les suggestions. |
| A3 | Devis et ventes B2B | **Standard à configurer** : Ventes et CRM [S6]. | Tester devis → commande → livraison → facture. | Définir un cas B2B représentatif. |
| A4 | Prix TTC B2C, HT B2B, TVA et exonérations | **Standard à configurer, à vérifier** : listes de prix, taxes et positions fiscales [S7]. | Paramétrage belge et cas étrangers à faire vérifier ; ne pas coder un taux fiscal en dur. | Valider les scénarios fiscaux et les prix de démonstration. |
| A5 | Leasing / location avec option d'achat B2B | **Écart à étudier** : aucun flux complet dans notre prototype. | Contrat, échéances, option d'achat et écritures restent à définir. | Obtenir les règles commerciales et comptables avant un choix technique. |
| B1 | Stock central et 10 magasins, par magasin | **Standard à configurer** : entrepôts, emplacements et transferts [S1]. | Choisir la structure des 10 magasins ; essayer un transfert avec numéro de série. | Vue globale et consultation par magasin. |
| B2 | Stock commun au POS et au site | **Standard à configurer, à vérifier** : applications reliées à la même base et disponibilité eCommerce [S4][S5]. | Mesurer quand la quantité change et empêcher les promesses incompatibles. | Règles de retrait et de rupture. |
| B3 | Achats fournisseurs et réapprovisionnement | **Standard à configurer** : Achats, fournisseurs et règles de réapprovisionnement [S2]. | Essayer une règle sur une pièce et vérifier la demande de prix créée. | Seuils et fournisseur pilote. |
| C1 | Assemblage des vélos en pièces | **Standard à configurer** : Fabrication, nomenclature et ordre de fabrication [S3]. | Essayer un vélo fini suivi en série avec une configuration de pièces variable ; vérifier consommation des pièces. Le client ne demande pas de fabrication sur mesure. | Nomenclature et étapes de montage à présenter. |
| C2 | SAV, entretiens et historique des réparations | **Standard à essayer** : Réparations suit produit et numéro de série [S8]. **Prototype** : état « entretien » après location. | Relier la fiche client/vélo, le retour, la réparation et sa facturation éventuelle. | Définir garantie, révision, réparation payante et historique attendu. |
| D1 | Réserver un vélo précis au comptoir | **Inventaire standard** pour les magasins, quantités et séries. **Sur mesure** pour le calendrier et la recherche par dates. | La liste du comptoir écarte les séries bloquées. Un transfert incompatible est refusé à la validation. | Confirmer les règles de transfert et de changement d'usage. |
| D2 | Réserver le même vélo en ligne | **Site Web standard** pour le site et le compte client. **Sur mesure** pour la page et la réservation par série. | La réservation Web apparaît dans le registre commun. Un essai en double au comptoir est refusé. | Valider les magasins et les vélos publiés sur le site. |
| D3 | Tarifs jour/semaine/mois dégressifs | **Sur mesure** pour les forfaits et la grille par magasin. **Facturation standard** pour les taxes du service. | Vérifier les forfaits et comparer le prix présenté avec la ligne de facture. | Faire approuver le tarif, la définition du mois, les arrondis et les dépassements. |
| D4 | État au départ et retour, contrôle obligatoire | **Sur mesure** pour les constats et les droits des transitions. | Le vélo reste bloqué pendant le contrôle et l'entretien. Le motif reste dans l'historique après un nouveau contrôle. | Valider le détail du constat et la liaison éventuelle à Réparations. |
| D5 | Caution, remboursement, dégâts | **Sur mesure** pour la trace de réception et restitution. **Facturation standard** pour les lignes, les taxes et les écritures. | Jouer les deux retours et montrer les écritures d'une facture validée en base de test. | Valider les modalités de perception, de restitution ou de retenue et leur traitement comptable. |
| E1 | Pistes et opportunités CRM | **Standard à configurer** : pipeline et équipes commerciales [S6]. | Répartir les leads entre siège et magasins ; vérifier les droits. | Définir les équipes et les étapes du pipeline. |
| E2 | Événements vélo | **Standard à essayer** : Événements [S9]. | Créer un événement pilote et un formulaire d'inscription. | Choisir essai, randonnée ou salon pour la démonstration. |
| E3 | E-mailing commercial | **Standard à essayer** : E-mail Marketing [S10]. | Listes, consentement et désinscription à vérifier avant envoi. | Choisir une campagne de test sans vrais destinataires. |
| E4 | Enquête après vente ou entretien | **Standard à essayer** : Sondages [S11]. | Déclenchement automatique lié à la vente/entretien à vérifier ; pas réalisé. | Choisir question, délai et canal d'envoi. |
| F1 | Recrutement et suivi des candidatures | **Standard à essayer** : Recrutement et étapes de candidature [S12]. | Configurer un poste fictif et les droits RH ; données réelles exclues de la démo. | Valider étapes et responsable du recrutement. |
| T1 | Facturation et comptabilisation du flux complet | **À vérifier dans Community** : Facturation visible dans notre instance ; « Accounting » demande une mise à niveau. | Démontrer une facture et les écritures réellement accessibles, avec localisation belge [S13]. Ne pas promettre les rapports Enterprise. | Définir jusqu'où va la démonstration comptable. |
| T2 | Accès vendeur, technicien, comptable, direction | **Prototype partiel** : groupes vendeur et technicien pour la location. | Droits sur coûts d'achat, clients, comptes, RH et visibilité entre magasins à tester. | Faire approuver une matrice de droits par rôle. |
| T3 | Client VIP : plus de 3 000 € d'achats, remise 1 % | **Écart à étudier** : listes de prix standard possibles [S7], calcul automatique du seuil absent de notre module. | Définir l'assiette du seuil et les avoirs/locations inclus. | Valider la règle avant automatisation. |
| T4 | Vélos d'occasion, taille et critères | **Standard à configurer, à vérifier** : produits, attributs et variantes. | Enregistrer l'état d'un vélo d'occasion et filtrer par taille sans valeurs codées en dur. | Valider les attributs utiles et la représentation d'une unité sérialisée. |
| T5 | Taux d'occupation de la location | **Sur mesure**. Heures louées sur le parc actuel du magasin. | Tester avec une location connue et contrôler le résultat sur une période. | Valider la formule et la portée attendue. |

Les mentions « standard » désignent une piste de configuration. Les choix de démo de la location et leurs limites sont détaillés dans le [guide](recette_location.md).

## 4. Décisions à obtenir lors de la rencontre client

| Priorité | Question précise | Pourquoi elle bloque une décision technique |
| --- | --- | --- |
| 1 | Le vélo de location est-il rattaché à un seul magasin pendant toute la réservation ? Le retour peut-il se faire ailleurs ? | Détermine le lien entre réservation, numéro de série, emplacement et transferts. |
| 1 | Une réservation web choisit-elle un **numéro de série précis** visible par le client ou un modèle puis attribution en magasin ? | Le client a demandé un vélo précis ; il faut valider comment cela se présente en ligne. |
| 1 | Que fait-on si un vélo réservé est vendu, transféré, abîmé ou non rendu ? | Détermine les blocages à ajouter à Stock/POS/eCommerce. |
| 1 | Quels prix jour/semaine/mois, caution, retards, annulations et dégâts ? | Nécessaire pour calcul, facture et remboursement. |
| 2 | Pour un vélo acheté puis monté, à quel moment le numéro de série est-il créé ? | Détermine la trace achat → assemblage → stock. |
| 2 | Quelles ventes B2B sont exonérées et quels documents doivent en résulter ? | Conditionne les positions fiscales et la démonstration. |
| 2 | Le seuil VIP de 3 000 € est-il HT ou TTC ? Inclut-il B2B, locations et avoirs ? | Évite une remise automatique erronée. |
| 2 | Qui peut voir prix d'achat, comptabilité, données clients, candidatures et autres magasins ? | Conditionne les groupes et règles d'accès. |
| 2 | Comment calculer le taux d'occupation des vélos et quelles vues globales/par magasin attend-on ? | Conditionne le rapport et les données de location à conserver. |
| 3 | Quel scénario de leasing/option d'achat doit réellement être démontré ? | Permet de limiter ce développement coûteux à un cas défini. |

### Développements candidats à soumettre au professeur

| Proposition | Résultat attendu | Décision client |
| --- | --- | --- |
| DEV-01 — Lier location et Stock | Une réservation bloque le vélo sérialisé du bon magasin pour les ventes, transferts et autres locations ; le retour et le contrôle rétablissent sa disponibilité. | À valider |
| DEV-02 — Réservation en ligne | Le site affiche les vélos louables selon les dates et le magasin, puis crée une réservation sans double attribution. | À valider |
| DEV-03 — Tarifs et caution | Le prix suit la grille approuvée ; la caution et les dégâts génèrent les documents et opérations convenus avec le client. | À valider après définition des règles |
| DEV-04 — Historique SAV du vélo | La réparation ou l'entretien est relié au numéro de série et à la fiche client, en réutilisant Réparations lorsque possible. | À valider après essai du standard |
| DEV-05 — Remise VIP automatique | Le client franchissant le seuil convenu reçoit la remise de 1 % sur les ventes éligibles. | À valider après définition de l'assiette |

**Décision à consigner pendant la rencontre :** pour chaque ligne, noter « accepté », « refusé » ou « à préciser », la date et la règle décidée. Aucun développement candidat n'est considéré comme validé par ce tableau.

## 5. Ordre de réalisation proposé

1. **Avant validation client :** installer dans une base de démonstration les applications nécessaires ; essayer un achat, une fabrication, un transfert, une vente et une facture avec des données fictives. Capturer les écrans. Ne pas ajouter de règle fiscale ou financière supposée.
2. **Rencontre client :** présenter les trois flux, la matrice et les décisions ci-dessus. Noter pour chaque écart : accepté, refusé ou à préciser, avec une personne responsable.
3. **Après validation :** intégrer d'abord la location au stock par numéro de série et magasin, puis les prix/cautions, puis la réservation web si retenue. Tester les collisions entre vente, transfert et location.
4. **Avant l'examen :** rejouer le flux complet depuis une base de démonstration propre ; documenter chaque configuration et chaque ligne de code que les membres du groupe doivent savoir expliquer.

### Captures à ajouter au dossier de soutenance

- Achats : fournisseur, commande et réception.
- Fabrication : nomenclature, ordre de montage, produit fini et numéro de série.
- Stock : disponibilité et transfert entre entrepôt central et magasin.
- Ventes : devis B2B, caisse B2C, commande web et facture selon ce qui aura été configuré.
- Location : réservation, refus d'un chevauchement, départ, retour, contrôle et éventuel entretien.
- Paramétrage : entrepôts, listes de prix, taxes et groupes d'accès utilisés dans la démonstration.

## 6. Sources techniques Odoo 19 consultées

- [S1] [Numéros de série](https://www.odoo.com/documentation/19.0/applications/inventory_and_mrp/inventory/product_management/product_tracking/serial_numbers.html).
- [S2] [Règles de réapprovisionnement](https://www.odoo.com/documentation/19.0/applications/inventory_and_mrp/inventory/warehouses_storage/replenishment/reordering_rules.html).
- [S3] [Nomenclatures de fabrication](https://www.odoo.com/documentation/19.0/applications/inventory_and_mrp/manufacturing/basic_setup/bill_configuration.html).
- [S4] [Livraison et retrait en magasin](https://www.odoo.com/documentation/19.0/applications/websites/ecommerce/shipping.html).
- [S5] [Produits et stock eCommerce](https://www.odoo.com/documentation/19.0/applications/websites/ecommerce/configuration/products.html).
- [S6] [CRM : création de pistes et opportunités](https://www.odoo.com/documentation/19.0/applications/sales/crm/acquire_leads/email_manual.html).
- [S7] [Prix B2B/B2C et positions fiscales](https://www.odoo.com/documentation/19.0/applications/finance/accounting/taxes/B2B_B2C.html).
- [S8] [Ordres de réparation](https://www.odoo.com/documentation/19.0/applications/inventory_and_mrp/repairs/repair_orders.html).
- [S9] [Événements](https://www.odoo.com/documentation/19.0/applications/marketing/events.html).
- [S10] [E-mail Marketing](https://www.odoo.com/documentation/19.0/applications/marketing/email_marketing.html).
- [S11] [Sondages](https://www.odoo.com/documentation/19.0/applications/marketing/surveys.html).
- [S12] [Recrutement](https://www.odoo.com/documentation/19.0/applications/hr/recruitment.html).
- [S13] [Localisation belge](https://www.odoo.com/documentation/19.0/applications/finance/fiscal_localizations/belgium.html).

Ces pages décrivent Odoo 19 en général. La présence et le comportement de chaque fonction dans **notre instance Community** doivent être vérifiés avant de marquer une ligne « couverte » dans la version finale.

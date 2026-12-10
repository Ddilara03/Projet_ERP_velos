# Répartition du projet Odoo pour trois personnes

| Personne | Partie à terminer |
| --- | --- |
| **Dilara** | **D. Location de vélos**, à partir du module `velo_location` déjà commencé |
| **Membre 2** | **B, C et F. Achats, stock, atelier et recrutement**, avec l'enquête après entretien |
| **Membre 3** | **A et E. Ventes, facturation et relation client**, avec le site, le CRM, les événements, les campagnes et l'enquête après vente |

## 1. Dilara — Location de vélos

1. **Tester le parcours déjà présent.** Sur un vélo de test numéroté, montrer la réservation au comptoir, le refus de deux réservations qui se chevauchent, la remise du vélo, le retour et le contrôle. Tester aussi le cas où le vélo part à l'atelier. Noter ce qui fonctionne déjà dans la [recette de location](recette_location.md).
2. **Relier le module au vrai stock.** Avec le membre 2, rattacher chaque vélo de location à son numéro de série et au magasin où il se trouve. Faire en sorte qu'une réservation, une location en cours ou un contrôle en attente bloquent les actions incompatibles. Tester le retour à la disponibilité après contrôle et la remise en vente d'un vélo retiré du parc. Faire valider les règles de transfert et de changement d'usage.
3. **Brancher la réservation sur le site.** Le membre 3 prépare le site et le point d'entrée de la page. Dilara pilote la disponibilité aux dates demandées et la création de la réservation dans le même module qu'au comptoir. Tester sur le site et au comptoir qu'une même unité ne peut pas être réservée deux fois.
4. **Gérer le prix, la caution et les dégâts.** Avec le membre 3, proposer au professeur des exemples de tarifs dégressifs à la journée, à la semaine et au mois. Une fois les règles validées, ajouter le calcul au module et relier les opérations prévues à la facturation. Tester une caution rendue après un retour normal et un retour avec dégâts facturés.
5. **Présenter le taux d'occupation et documenter le module.** Faire valider la formule et la période de calcul, puis montrer l'indicateur sur les données de démo. Rédiger le guide de location et expliquer les états, les droits et les règles qui empêchent la double réservation.

**Pour la démo**, Dilara présente une location complète, du choix du vélo jusqu'au contrôle et au traitement de la caution. La réservation en ligne et le retour avec dégâts sont des scénarios à préparer sur la même base.

## 2. Membre 2 — Achats, stock, atelier et recrutement

1. **Configurer le réseau.** Créer une société, l'entrepôt central et les emplacements ou entrepôts des magasins. Commencer avec un magasin pilote, puis étendre la configuration aux **10 points de vente** de l'énoncé. Montrer le stock par magasin, le total réseau et un transfert entre sites.
2. **Créer le catalogue commun.** Configurer fournisseurs, pièces, accessoires, vélos finis, tailles, vélos d'occasion avec leur état et numéros de série. Préparer deux unités de démo, l'une destinée à la vente et l'autre à la location. Distinguer les deux parcs avec Dilara et transmettre au membre 3 les produits à publier et la source du stock.
3. **Faire tourner la chaîne d'approvisionnement.** Configurer une règle de réapprovisionnement, commander les pièces, les réceptionner à la centrale, définir une nomenclature et exécuter un ordre de fabrication. Enregistrer les pièces consommées, les vélos assemblés, leurs numéros de série et leur transfert vers le magasin pilote.
4. **Mettre en place le SAV.** Ouvrir puis clôturer un entretien ou une réparation, retrouver l'historique du vélo et relier le retour de location à l'atelier avec Dilara selon le processus validé. Configurer le déclenchement de l'enquête après entretien avec le modèle de sondage préparé par le membre 3. Si l'automatisation manque dans Community, documenter l'écart et faire valider la solution.
5. **Configurer le recrutement.** Créer un poste fictif, les étapes de candidature et un compte RH de test. Vérifier qu'un vendeur ne peut pas consulter les candidatures. Documenter les réglages stock, atelier et RH.

**Pour la démo**, le membre 2 montre l'achat, la réception, le montage et le transfert des vélos que les deux autres membres utilisent ensuite. Il prépare aussi un exemple de SAV et une candidature fictive.

## 3. Membre 3 — Ventes, facturation et relation client

1. **Configurer les ventes en magasin.** Relier une caisse au magasin pilote et à son stock, puis configurer les points de vente des dix magasins. Tester une vente B2C en caisse avec prix TTC et vérifier la mise à jour du stock.
2. **Configurer la boutique en ligne.** Publier une sélection du catalogue, proposer des accessoires, tester une commande en livraison et une en retrait et contrôler la disponibilité du stock utilisé par le site. Préparer la page de location avec Dilara, qui pilote la réservation.
3. **Configurer le B2B et la facturation.** Tester la chaîne devis → commande → livraison → facture → paiement et montrer la comptabilisation disponible dans l'instance Community. Préparer un cas B2B avec prix HT et un cas étranger validé par le professeur. Configurer les éléments de facturation de la location en soutien à Dilara.
4. **Préparer le VIP et le leasing.** Proposer un exemple de client qui dépasse 3 000 € d'achats et reçoit 1 % de remise. Faire valider la base de calcul et les ventes éligibles avant d'automatiser la règle. Pour le leasing B2B, faire valider un exemple de contrat avec durée, échéances et option d'achat, puis configurer ou mettre en œuvre le flux retenu.
5. **Configurer le CRM et le marketing.** Préparer une piste, une opportunité, un événement avec inscription et une campagne sur des contacts fictifs. Créer le modèle d'enquête et configurer le déclenchement après vente. Transmettre le modèle au membre 2 pour le déclenchement après entretien. Documenter les ventes, le web, la facturation et le marketing.

**Pour la démo**, le membre 3 montre une vente du vélo préparé par le membre 2, sa facture et son paiement. Il garde des cas courts prêts pour le devis B2B, la boutique et la relation client.

## Ce que vous finalisez ensemble

1. **Un seul jeu de données sur l'instance Odoo Community de démo.** Le membre 2 crée les produits, le magasin pilote et les vélos numérotés. Le membre 3 les reprend pour le POS, le site et la facturation. Dilara les utilise pour les essais de disponibilité et de location. Chacun peut préparer sa partie en parallèle sur sa copie.
2. **Une GAP analysis commune.** Chacun remplit ses lignes dans la [GAP analysis](gap_analysis.md) avec le résultat réel dans Community, l'écart éventuel et la solution proposée. Le professeur valide les développements sur mesure. Les droits précis des vendeurs, techniciens, comptables, RH et direction sont à confirmer, puis à vérifier avec des comptes de test.
3. **Une documentation et une répétition.** Chaque membre fournit ses étapes de configuration et un mini guide avec captures. Répétez sur la même instance avec deux vélos distincts, depuis l'achat des pièces et le montage jusqu'à la vente de l'un et la location de l'autre. Vérifiez la facture et la comptabilisation prévue. Chacun doit pouvoir expliquer la configuration et le code des autres à l'examen.

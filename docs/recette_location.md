# Guide et recette de location de vélos

## Configuration

1. Dans Inventaire, créer un magasin et placer au moins un produit stockable suivi par numéro de série dans son emplacement Stock. Sur le numéro de série, renseigner l'usage **Location**.
2. Dans **Location vélos → Tarifs par magasin**, renseigner le jour, la semaine, 30 jours, la caution, le fuseau horaire et deux produits de type service pour la location et les dégâts. Sélectionner le site Web, le nom affiché et la devise pour ce magasin. Le prix et sa devise sont conservés à la confirmation.
3. Créer un utilisateur **Location vélos / Vendeur** et un utilisateur **Location vélos / Technicien**. La création et la validation d'une facture passent par les autorisations de l'application Facturation.
4. Sur chaque fiche produit, ajouter une photo et activer **Afficher dans le catalogue de location**. Renseigner le type, les caractéristiques et le coefficient tarifaire du vélo. Un coefficient de 1,28 donne un prix de 32 € / jour pour un tarif de base de 25 €.

## Faire une location

1. Au comptoir, choisir le client, le magasin, le vélo et les dates, puis confirmer. Sur le site **Louer un vélo**, un client connecté choisit le magasin et la période. Vérifier la référence confirmée dans la liste Odoo.
2. Au départ, saisir la référence du reçu de caution et cliquer **Confirmer la réception de la caution**. Renseigner l'état du vélo et cliquer **Remettre le vélo** pendant le créneau.
3. Au retour, saisir l'état et cliquer **Enregistrer le retour**. Le technicien renseigne sa conclusion. Si un défaut nécessite une réparation, cliquer **Envoyer en entretien**, puis **Entretien terminé** une fois la réparation effectuée. Valider ensuite le nouveau contrôle.
4. Quand la location est **Terminée**, saisir la référence de restitution et cliquer **Confirmer la restitution de la caution**. En présence de dégâts, le technicien renseigne le motif et le montant avant de valider le contrôle. La facture contient une ligne location et une ligne dégâts le cas échéant.
5. Cliquer **Créer ou ouvrir la facture** avec un compte habilité. Vérifier les lignes, la fiscalité et le journal avant de valider la facture dans Odoo. La caution fait l'objet d'un suivi séparé dans la location. Le vendeur enregistre la preuve de l'opération réalisée au comptoir.

## Essais à montrer

| Scénario | Résultat attendu |
| --- | --- |
| Refaire au comptoir la réservation aux mêmes dates que sur le site | Refus du doublon |
| Valider une sortie vers un autre magasin alors que le vélo est réservé | Refus dans Inventaire |
| Transférer un vélo libre vers un autre magasin | Le vélo n'est proposé que dans son magasin d'arrivée |
| Essayer un deuxième départ pendant un entretien | Refus jusqu'au contrôle final |
| Rendre un vélo sans défaut puis avec dégâts | Caution restituée et facture de location seule ou avec une ligne dégâts |
| Calculer **Occupation du parc** sur une période | Heures réelles de location rapportées aux heures du parc actuel du magasin |

## Règles utilisées pour la démo

- La grille initiale est de 25 € par jour, 100 € par semaine et 300 € par tranche de 30 jours, avec une caution de 100 €. La durée est arrondie au jour supérieur. Le calcul choisit le forfait le moins cher qui couvre les jours facturés et applique le coefficient du modèle. Les montants affichés sont à valider avec le client.
- Chaque ligne de réservation correspond à un seul vélo. La confirmation en ligne demande un compte Odoo. La caution est traitée au comptoir, puis tracée dans la fiche. Les règles définitives de caution, de fiscalité et de retour dans un autre magasin restent à convenir avec le client.
- Le stock vérifie l'affectation du vélo et contrôle la validation des sorties. Le départ et le retour mettent à jour les statuts de location. Le taux d'occupation donne une mesure sur le parc actuel du magasin, avec les heures réelles passées en location.

## Repères techniques

- `models/rental.py` applique les mêmes règles au comptoir et sur le site. La confirmation enregistre le prix, les articles de facturation et la caution convenus.
- `models/stock_move.py` protège la sortie physique du parc dans Inventaire. Les opérations sensibles sérialisent leurs écritures sur la fiche du numéro de série.
- `controllers/rental.py` limite l'affichage aux magasins publiés sur le site, valide les dates dans leur fuseau et utilise le client connecté pour réserver.
- `scripts/prepare_rental_catalog.py` installe le catalogue Échappée Vélo depuis le shell Odoo. Les trois photos produit et le visuel d'accueil se trouvent dans `addons/velo_location/static/src/img/`. Les anciennes locations de test restent consultables dans Odoo.

## Photographies du catalogue

Les quatre images ont été créées avec ImageGen. Les originaux ont été optimisés en WebP et les photos des vélos sont chargées sur les fiches produit Odoo.

- **Visuel d’accueil**. Use case: photorealistic-natural. Asset type: wide landscape hero image for an independent Belgian bicycle rental store website. A quiet Belgian neighborhood street with soft warm afternoon sun, warm light-brick storefront and dark green wooden door, slightly blurred planted sidewalk. One elegant sage-green step-through city bicycle with rear rack and cream tire sidewalls leans near the entrance, prominently in the center-right with complete visible wheels. Editorial travel photography, inviting, modern European style, realistic geometry and material, a warm neutral palette with sage accents. No writing or signage, no people, no logos or watermark. The page places copy beside the crop, do not add lettering.
- **Cité 7**. Use case: product-mockup. Asset type: landscape 3:2 photography for a Belgian bicycle rental catalog, same series of warm-grey studio product photos. Primary request: one realistic sage-green city bicycle, a low step-through frame, cream sidewall tires, a natural saddle, matching full mudguards and a small rear rack. Show the complete single bicycle, both wheels and pedals intact, drive-side almost perfect side profile, facing left, centered with margin above, below, and at both ends. Seamless warm pale grey studio floor and backdrop with soft natural shadow, crisp frame and spokes, neutral editorial daylight. No rider, props, writing, logos, brand marks, or watermarks.
- **Traverse Gravel**. Use case: product-mockup. Asset type: landscape 3:2 photography for a Belgian bicycle rental catalog, same series of warm-grey studio product photos. Primary request: one realistic terracotta-orange gravel bicycle with a rigid fork, black drop handlebars, moderately wide finely treaded tires and disc brakes, no bags and no mudguards. Show the complete single bicycle, both wheels and pedals intact, drive-side almost perfect side profile, facing left, centered with margin above, below, and at both ends. Seamless warm pale grey studio floor and backdrop, soft natural shadow, crisp editorial daylight. No text, logo, watermark, people or props.
- **Horizon Électrique**. Use case: product-mockup. Asset type: landscape 3:2 photography for a Belgian bicycle rental catalog, same series of warm-grey studio product photos. Primary request: one realistic matte midnight navy electric touring bicycle, step-through frame with visibly integrated downtube battery and mid-drive motor, flat handlebars, black fenders, rear pannier rack, disc brakes and stock upright saddle. Show the complete single bicycle, both wheels and pedals intact, drive-side almost perfect side profile, facing left, centered with generous margin above, below, and at both ends. Seamless warm pale grey studio floor and backdrop, soft natural shadow, crisp editorial daylight. No brand labels, text, watermarks or people.

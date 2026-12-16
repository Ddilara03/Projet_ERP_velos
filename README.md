# Projet ERP vélos

Projet d'examen : mise en place d'Odoo Community pour une chaîne de 10 magasins de vélos.

## État du projet

Le dépôt cible **Odoo Community 19.0**. `velo_location` relie la réservation au stock du magasin et propose un parcours au comptoir et sur le site.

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
4. Dans **Applications**, chercher **Location de vélos** et l'installer. Si le module n'apparaît pas, activer le mode développeur puis mettre à jour la liste des applications.
5. Dans les utilisateurs Odoo, attribuer les groupes **Location vélos / Vendeur** et **Location vélos / Technicien**. Un gestionnaire de Stock peut renseigner l'usage **Location** sur la fiche d'un numéro de série.

Pour lire les journaux : `docker compose logs -f odoo`. Pour arrêter sans effacer les données : `docker compose down`.

Le fichier `compose.yaml` sert au développement local : la base PostgreSQL et les fichiers Odoo sont conservés dans des volumes Docker. Le port local utilisé est `8070` pour éviter de gêner une autre instance Odoo sur `8069`.

## Pour travailler en groupe

1. Cloner ce dépôt.
2. Ajouter le dossier `addons` au chemin des modules personnalisés de votre instance Odoo 19.
3. Installer **Location de vélos**. Le module installe aussi Inventaire, Site Web et Facturation.
4. Créer une branche pour chaque changement et proposer une pull request pour que les autres membres puissent le relire.

## Catalogue et location de vélos

Ouvrir [/location-velos](http://localhost:8070/location-velos) pour voir le catalogue Échappée Vélo. Le site affiche les produits activés dans leur onglet **Catalogue de location** et présents dans le magasin. Le comptoir et le site utilisent les mêmes réservations. Le prix est fixé à la confirmation. Le vendeur enregistre la caution, le départ et le retour. Le technicien valide le contrôle et le gestionnaire de facturation prépare la facture de location et des éventuels dégâts. Le [guide de location](docs/recette_location.md) décrit la configuration et les essais.

## Prochaines étapes du cours

- Réaliser la GAP analysis avec le client : distinguer la configuration standard d'Odoo des développements à valider.
- Décrire le flux choisi pour la démonstration, de l'achat au montage puis à la vente ou à la location et à la comptabilisation.
- Ajouter uniquement les modules et la configuration nécessaires aux besoins validés.
- Documenter les choix et les manipulations que chaque membre du groupe devra expliquer à l'examen.

## Modules installés et configuration du site

Les sources personnalisées sont dans addons/. Les modules standard Odoo sont fournis par Odoo 19 et ne sont pas copiés dans ce dépôt.

| Module | Rôle |
| --- | --- |
| velo_location | Location, stock sérialisé, contrôle, facturation et site |
| velo_base | Base minimale du projet |
| repair_survey_automation | Invitation après réparation |
| velo_feedback | Enquête locale après vente ou passage en caisse |
| velo_retrait | Adaptation du retrait pour les magasins fictifs |
| openacademy | Application pédagogique indépendante présente dans l’instance de référence |

Les modules standard comprennent notamment Stock, Site Web, Facturation, Ventes, Point de Vente, Réparations et Sondages. Les dépendances sont déclarées dans les manifestes. Le retrait dépend de website_sale_collect, à vérifier dans votre distribution.

### Recréer le catalogue dans une base de démonstration

Après création de la base erp_velos et installation de Location de vélos, exécuter les scripts dans cet ordre. Ils créent des données de démonstration et modifient la base. Utiliser une base dédiée.

Dans PowerShell, depuis le dépôt avec Docker Compose démarré

```powershell
Get-Content -Raw -Encoding UTF8 scripts/prepare_rental_catalog.py | docker compose exec -T odoo odoo shell -d erp_velos --no-http
Get-Content -Raw -Encoding UTF8 scripts/prepare_web_stores.py | docker compose exec -T odoo odoo shell -d erp_velos --no-http
```

Ouvrir http://localhost:8070/location-velos. Le premier script ajoute le menu Louer un vélo, les services, le magasin pilote, les tarifs et les vélos illustrés. Le second ajoute les dix magasins, leurs grilles et un vélo sérialisé par magasin. Le site et les données de stock sont enregistrés en base. Le script de factures prepare_rental_demo.py est facultatif et crée des opérations de démonstration supplémentaires.

Pour reproduire les autres applications, les installer depuis Applications après mise à jour de la liste. Les manifestes chargent les enquêtes de vente et réparation. Sur une base existante contenant déjà ces enquêtes, vérifier les doublons avant de mettre à jour les modules. Le lien de réponse après réparation reste à vérifier avec les droits du visiteur.

Le prompt de reprise pour les collègues se trouve dans docs/prompt_collegues.md.

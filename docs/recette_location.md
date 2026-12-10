# Recette du premier parcours de location

Préparer un produit stockable suivi par numéro de série et un lot correspondant. Dans la fiche du numéro de série, renseigner l'usage **Location**. Attribuer les groupes **Location vélos / Vendeur** et **Location vélos / Technicien** à deux utilisateurs internes distincts.

1. Le vendeur crée une location avec un client, un numéro de série et une période valide, puis la confirme. Résultat attendu : état **Confirmée**.
2. Le vendeur crée une seconde location du même vélo sur une période qui chevauche la première. Résultat attendu : confirmation refusée.
3. Le vendeur crée une location du même vélo sur une période qui commence après la fin de la première. Résultat attendu : confirmation possible.
4. Le vendeur essaie de remettre un vélo avant le début prévu. Résultat attendu : départ refusé. Il crée ensuite une location dont la période inclut l'heure actuelle, renseigne l'état au départ et remet le vélo. Résultat attendu : état **En location** et date réelle de départ enregistrée.
5. Le vendeur renseigne l'état au retour et enregistre le retour. Résultat attendu : état **À contrôler** ; une nouvelle remise de ce vélo est refusée.
6. Le technicien renseigne sa conclusion et valide le contrôle. Résultat attendu : état **Terminée**. En cas de défaut, il envoie la location en **Entretien**, puis la ramène à **À contrôler** pour un nouveau contrôle.
7. Essayer de confirmer une location avec un numéro de série destiné à la vente ou un produit qui n'est pas suivi en série. Résultat attendu : refus.

Cette recette vérifie le parcours du module. Elle ne prouve pas l'intégration aux mouvements de stock, au POS, au site web ou à la comptabilité.

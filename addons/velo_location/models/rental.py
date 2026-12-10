from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError


class VeloRental(models.Model):
    _name = "velo.rental"
    _description = "Location de vélo"
    _order = "date_start desc, id desc"

    name = fields.Char(string="Référence", readonly=True, copy=False, default="Nouvelle location")
    partner_id = fields.Many2one("res.partner", string="Client", required=True)
    lot_id = fields.Many2one("stock.lot", string="Vélo (numéro de série)", required=True)
    date_start = fields.Datetime(string="Début prévu", required=True)
    date_end = fields.Datetime(string="Fin prévue", required=True)
    actual_departure = fields.Datetime(string="Départ réel", readonly=True, copy=False)
    actual_return = fields.Datetime(string="Retour réel", readonly=True, copy=False)
    departure_note = fields.Text(string="État au départ")
    return_note = fields.Text(string="État au retour")
    inspection_note = fields.Text(string="Conclusion du contrôle")
    state = fields.Selection([
        ("draft", "Brouillon"),
        ("confirmed", "Confirmée"),
        ("ongoing", "En location"),
        ("inspection", "À contrôler"),
        ("maintenance", "Entretien"),
        ("done", "Terminée"),
        ("cancelled", "Annulée"),
    ], string="Statut", default="draft", required=True, readonly=True, copy=False)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            vals["state"] = "draft"
        rentals = super().create(vals_list)
        for rental in rentals:
            rental.name = "LOC/%05d" % rental.id
        return rentals

    @api.constrains("date_start", "date_end")
    def _check_period(self):
        for rental in self:
            if rental.date_end <= rental.date_start:
                raise ValidationError(_("La fin doit être après le début de la location."))

    def _require_role(self, group):
        if not (self.env.su or self.env.user.has_group("base.group_system")
                or self.env.user.has_group(group)):
            raise AccessError(_("Vous n'avez pas le rôle requis pour cette action."))

    def _check_bike_and_availability(self):
        self.ensure_one()
        if self.lot_id.bike_use != "rental" or self.lot_id.product_id.tracking != "serial":
            raise ValidationError(_("Choisissez un vélo destiné à la location et suivi en série."))
        other = self.search([
            ("id", "!=", self.id),
            ("lot_id", "=", self.lot_id.id),
            ("state", "in", ["confirmed", "ongoing"]),
            ("date_start", "<", self.date_end),
            ("date_end", ">", self.date_start),
        ], limit=1)
        if other:
            raise ValidationError(_("Ce vélo est déjà réservé sur cette période."))

    def _check_no_pending_inspection(self):
        self.ensure_one()
        if self.search_count([
            ("id", "!=", self.id),
            ("lot_id", "=", self.lot_id.id),
            ("state", "in", ["inspection", "maintenance"]),
        ]):
            raise ValidationError(_("Le vélo attend un contrôle ou un entretien."))

    def write(self, vals):
        protected = {"partner_id", "lot_id", "date_start", "date_end"} & vals.keys()
        if protected and "state" in vals:
            raise ValidationError(_("Modifiez d'abord le brouillon, puis changez son statut."))
        if protected:
            self._require_role("velo_location.group_rental_seller")
            if any(rental.state != "draft" for rental in self):
                raise ValidationError(_("La réservation confirmée ne peut plus être modifiée."))
        note_roles = {
            "departure_note": ("confirmed", "velo_location.group_rental_seller"),
            "return_note": ("ongoing", "velo_location.group_rental_seller"),
            "inspection_note": ("inspection", "velo_location.group_rental_technician"),
        }
        for field_name, (expected_state, group) in note_roles.items():
            if field_name in vals:
                self._require_role(group)
                if any(rental.state != expected_state for rental in self):
                    raise ValidationError(_("Ce constat ne peut pas être modifié dans ce statut."))

        if "state" not in vals:
            return super().write(vals)

        self.ensure_one()
        target = vals["state"]
        transitions = {
            ("draft", "confirmed"): "velo_location.group_rental_seller",
            ("draft", "cancelled"): "velo_location.group_rental_seller",
            ("confirmed", "ongoing"): "velo_location.group_rental_seller",
            ("confirmed", "cancelled"): "velo_location.group_rental_seller",
            ("ongoing", "inspection"): "velo_location.group_rental_seller",
            ("inspection", "done"): "velo_location.group_rental_technician",
            ("inspection", "maintenance"): "velo_location.group_rental_technician",
            ("maintenance", "inspection"): "velo_location.group_rental_technician",
        }
        group = transitions.get((self.state, target))
        if not group:
            raise ValidationError(_("Ce changement de statut n'est pas autorisé."))
        self._require_role(group)

        vals = dict(vals)
        if target == "confirmed":
            self._check_bike_and_availability()
            self._check_no_pending_inspection()
        elif target == "ongoing":
            departure_time = fields.Datetime.now()
            if not self.date_start <= departure_time < self.date_end:
                raise ValidationError(_(
                    "Le départ doit avoir lieu pendant la période prévue. "
                    "Vérifiez les dates de la location."
                ))
            self._check_bike_and_availability()
            self._check_no_pending_inspection()
            if not (vals.get("departure_note") or self.departure_note):
                raise ValidationError(_("Renseignez l'état du vélo au départ."))
            vals["actual_departure"] = departure_time
        elif target == "inspection" and self.state == "ongoing":
            if not (vals.get("return_note") or self.return_note):
                raise ValidationError(_("Renseignez l'état du vélo au retour."))
            vals["actual_return"] = fields.Datetime.now()
            vals["inspection_note"] = False
        elif target == "inspection":
            vals["inspection_note"] = False
        elif target in ("done", "maintenance"):
            if not (vals.get("inspection_note") or self.inspection_note):
                raise ValidationError(_("Renseignez la conclusion du contrôle."))
        return super().write(vals)

    def action_confirm(self):
        for rental in self:
            rental.write({"state": "confirmed"})

    def action_start(self):
        for rental in self:
            rental.write({"state": "ongoing"})

    def action_return(self):
        for rental in self:
            rental.write({"state": "inspection"})

    def action_approve_inspection(self):
        for rental in self:
            rental.write({"state": "done"})

    def action_request_maintenance(self):
        for rental in self:
            rental.write({"state": "maintenance"})

    def action_maintenance_done(self):
        for rental in self:
            rental.write({"state": "inspection"})

    def action_cancel(self):
        for rental in self:
            rental.write({"state": "cancelled"})

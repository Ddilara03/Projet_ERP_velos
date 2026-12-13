from odoo import _, fields, models
from odoo.exceptions import ValidationError


class VeloRentalReport(models.TransientModel):
    _name = "velo.rental.report"
    _description = "Occupation du parc de location"

    warehouse_id = fields.Many2one("stock.warehouse", string="Magasin", required=True)
    date_start = fields.Datetime(string="Début de la période", required=True)
    date_end = fields.Datetime(string="Fin de la période", required=True, default=fields.Datetime.now)
    bike_count = fields.Integer("Vélos du parc actuel", readonly=True)
    rented_hours = fields.Float("Heures louées", digits=(16, 2), readonly=True)
    capacity_hours = fields.Float("Heures du parc", digits=(16, 2), readonly=True)
    occupancy = fields.Float("Taux d'occupation (%)", digits=(16, 2), readonly=True)

    def action_compute(self):
        self.ensure_one()
        if self.warehouse_id.company_id not in self.env.companies:
            raise ValidationError(_("Ce magasin ne fait pas partie de votre société active."))
        end = min(self.date_end, fields.Datetime.now())
        if self.date_start >= end:
            raise ValidationError(_("Choisissez une période passée dont la fin suit le début."))
        rentals = self.env["velo.rental"]
        lots = rentals._stock_bikes(self.warehouse_id, require_free=False)
        actual = rentals.search([
            ("warehouse_id", "=", self.warehouse_id.id), ("lot_id", "in", lots.ids),
            ("actual_departure", "<", end), "|",
            ("actual_return", ">", self.date_start), ("state", "=", "ongoing"),
        ], order="lot_id, actual_departure")
        # Merge intersecting intervals for historical records from older versions.
        last_end_by_bike = {}
        rented_hours = 0.0
        for rental in actual:
            previous_end = last_end_by_bike.get(rental.lot_id.id, self.date_start)
            interval_start = max(self.date_start, rental.actual_departure, previous_end)
            interval_end = min(end, rental.actual_return or end)
            if interval_end > interval_start:
                rented_hours += (interval_end - interval_start).total_seconds() / 3600
                last_end_by_bike[rental.lot_id.id] = interval_end
        capacity = len(lots) * (end - self.date_start).total_seconds() / 3600
        self.write({
            "bike_count": len(lots), "rented_hours": rented_hours, "capacity_hours": capacity,
            "occupancy": 100 * rented_hours / capacity if capacity else 0,
        })
        return {
            "type": "ir.actions.act_window", "name": _("Occupation du parc"),
            "res_model": self._name, "view_mode": "form", "res_id": self.id, "target": "current",
        }

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class StockLot(models.Model):
    _inherit = "stock.lot"

    bike_use = fields.Selection(
        [("sale", "Vente"), ("rental", "Location")],
        string="Usage du vélo",
        tracking=True,
        copy=False,
    )
    bike_condition = fields.Selection(
        [("new", "Neuf"), ("used", "Occasion")],
        string="État du vélo",
        tracking=True,
        copy=False,
    )
    bike_condition_note = fields.Text(string="Précisions sur l'état")
    rental_stock_revision = fields.Integer(default=0, copy=False)

    def _lock_rental_stock(self):
        # A write makes concurrent operations retry with a fresh transaction snapshot.
        for lot in self.sorted("id"):
            self.env.cr.execute(
                "UPDATE stock_lot SET rental_stock_revision = COALESCE(rental_stock_revision, 0) + 1 WHERE id = %s",
                [lot.id],
            )

    @api.constrains("name", "product_id", "bike_use")
    def _check_bike_serial(self):
        for lot in self.filtered("bike_use"):
            if lot.product_id.tracking != "serial":
                raise ValidationError(_("Un vélo doit être suivi par numéro de série."))
            duplicate = self.search([
                ("id", "!=", lot.id),
                ("name", "=", lot.name),
                ("bike_use", "!=", False),
            ], limit=1)
            if duplicate:
                raise ValidationError(_("Ce numéro de série est déjà attribué à un autre vélo."))

    def write(self, vals):
        if "bike_use" in vals and vals["bike_use"] != "rental":
            rental_lots = self.filtered(lambda lot: lot.bike_use == "rental")
            rental_lots._lock_rental_stock()
            if rental_lots and self.env["velo.rental"].sudo().search_count([
                ("lot_id", "in", rental_lots.ids),
                "|", ("state", "in", ["ongoing", "inspection", "maintenance"]),
                "&", ("state", "=", "confirmed"), ("date_end", ">", fields.Datetime.now()),
            ]):
                raise ValidationError(_(
                    "Impossible de changer l'usage d'un vélo avec une location ou un contrôle ouvert."
                ))
        return super().write(vals)

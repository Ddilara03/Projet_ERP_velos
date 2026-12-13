from odoo import _, fields, models
from odoo.exceptions import ValidationError
from odoo.tools import float_compare


class StockMoveLine(models.Model):
    _inherit = "stock.move.line"

    def _action_done(self):
        bike_lines = self.filtered(lambda line: line.lot_id.bike_use == "rental" and float_compare(
            line.quantity, 0, precision_rounding=line.product_uom_id.rounding,
        ) > 0)
        bike_lines.lot_id._lock_rental_stock()
        rentals = self.env["velo.rental"].sudo()
        for line in bike_lines:
            if line.location_id.usage != "internal":
                continue
            if line.location_dest_id.usage == "customer":
                raise ValidationError(_("Le vélo %s appartient au parc de location.", line.lot_id.name))
            if (line.location_id.warehouse_id and line.location_dest_id.usage == "internal"
                    and line.location_dest_id.warehouse_id == line.location_id.warehouse_id):
                # Only allow moves within the same reservable stock subtree.
                stock = line.location_id.warehouse_id.lot_stock_id
                if f"/{stock.id}/" in f"/{line.location_dest_id.parent_path}":
                    continue
            if rentals.search_count([
                ("lot_id", "=", line.lot_id.id), "|",
                ("state", "in", ["ongoing", "inspection", "maintenance"]),
                "&", ("state", "=", "confirmed"), ("date_end", ">", fields.Datetime.now()),
            ], limit=1):
                raise ValidationError(_(
                    "Le vélo %s est réservé, en location ou en contrôle et doit rester affecté à son magasin.",
                    line.lot_id.name,
                ))
        return super()._action_done()

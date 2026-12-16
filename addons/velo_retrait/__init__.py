from odoo import models
from odoo.http import request
from odoo.addons.website_sale_collect import utils


class LocalPickup(models.Model):
    _inherit = "delivery.carrier"

    def _in_store_get_close_locations(self, partner_address, product_id=None):
        # The training stores share one fictional postal code. Avoid remote geocoding.
        if not self.warehouse_ids or not all(
            wh.partner_id.name == "Cycles Démo " + wh.code for wh in self.warehouse_ids
        ):
            return super()._in_store_get_close_locations(partner_address, product_id)
        product = self.env["product.product"]
        if product_id and str(product_id).isdigit():
            product = product.browse(int(product_id)).exists()
        locations = []
        for wh in self.warehouse_ids.sorted("code"):
            data = wh._prepare_pickup_location_data()
            if not data:
                continue
            stock = (utils.format_product_stock_values(product, wh.id) if product
                     else {"in_stock": bool(request.cart and request.cart._is_in_stock(wh.id))})
            data["additional_data"] = {"in_store_stock_data": stock}
            locations.append(data)
        return locations

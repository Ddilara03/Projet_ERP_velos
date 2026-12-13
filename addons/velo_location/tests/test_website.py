from datetime import timedelta
from urllib.parse import urlencode

from lxml import html

from odoo import fields
from odoo.exceptions import ValidationError
from odoo.tests import HttpCase, new_test_user, tagged


@tagged("post_install", "-at_install")
class TestRentalWebsite(HttpCase):
    def test_portal_booking_and_counter_share_availability(self):
        website = self.env.ref("website.default_website")
        company = website.company_id
        warehouse = self.env["stock.warehouse"].search([("company_id", "=", company.id)], limit=1)
        product = self.env["product.product"].create({
            "name": "Vélo web test", "is_storable": True, "tracking": "serial", "rental_web_visible": True,
            "rental_price_factor": 1.28,
        })
        lot = self.env["stock.lot"].create({
            "name": "VELO-WEB-TEST", "product_id": product.id, "bike_use": "rental",
        })
        self.env["stock.quant"]._update_available_quantity(product, warehouse.lot_stock_id, 1, lot_id=lot)
        service = self.env["product.product"].create({"name": "Service location web", "type": "service"})
        service.taxes_id = self.env["account.tax"].create({
            "name": "Taxe de test web", "type_tax_use": "sale", "amount_type": "percent", "amount": 20,
            "price_include_override": "tax_excluded",
        })
        self.env["velo.rental.rate"].create({
            "warehouse_id": warehouse.id, "website_id": website.id, "timezone": "UTC",
            "storefront_currency_id": self.env.ref("base.EUR").id,
            "day_price": 25, "week_price": 100, "month_price": 300, "deposit_amount": 100,
            "rental_product_id": service.id, "damage_product_id": service.id,
        })
        portal = new_test_user(self.env, login="rental_portal_demo", groups="base.group_portal")
        start = (fields.Datetime.now() + timedelta(days=2)).replace(second=0, microsecond=0)
        end = start + timedelta(days=1)
        search = {
            "magasin": warehouse.id, "debut": start.strftime("%Y-%m-%dT%H:%M"),
            "fin": end.strftime("%Y-%m-%dT%H:%M"),
        }
        url = "/location-velos?" + urlencode(search)
        public = self.url_open(url, timeout=60)
        self.assertEqual(public.status_code, 200, public.text[:500])
        self.assertIn("Vélo web test", public.text)
        self.assertIn("Se connecter pour réserver", public.text)
        self.assertIn("38.40", public.text)
        self.assertIn("TTC", public.text)

        self.authenticate(portal.login, portal.login)
        page = self.url_open(url, timeout=60)
        token = html.fromstring(page.content).xpath(
            "//form[@action='/location-velos/reserver']/input[@name='csrf_token']/@value",
        )[0]
        payload = dict(search, velo=lot.id, csrf_token=token)
        result = self.url_open("/location-velos/reserver", data=payload, timeout=60)
        self.assertEqual(result.status_code, 200, result.text[:500])
        self.assertIn("Réservation confirmée", result.text)
        self.assertIn("38.40", result.text)

        rentals = self.env["velo.rental"]
        booking = rentals.search([("lot_id", "=", lot.id)])
        self.assertEqual(booking.state, "confirmed")
        self.assertEqual(booking.channel, "web")
        self.assertEqual(booking.partner_id, portal.partner_id)
        self.assertEqual(booking.currency_id, self.env.ref("base.EUR"))
        self.assertEqual(booking.rental_price, 32)
        counter = rentals.create({
            "partner_id": portal.partner_id.id, "lot_id": lot.id, "warehouse_id": warehouse.id,
            "date_start": start, "date_end": end,
        })
        with self.assertRaisesRegex(ValidationError, "déjà réservé"):
            counter.action_confirm()
        repeated = self.url_open("/location-velos/reserver", data=payload, timeout=60)
        self.assertEqual(repeated.status_code, 409, repeated.text[:500])
        product.rental_web_visible = False
        filtered = self.url_open("/location-velos?" + urlencode({"magasin": warehouse.id}), timeout=60)
        self.assertNotIn("Vélo web test", filtered.text)
        hidden = self.url_open("/location-velos/reserver", data=payload, timeout=60)
        self.assertEqual(hidden.status_code, 409, hidden.text[:500])
        self.assertIn("n'est plus disponible dans ce magasin", html.fromstring(hidden.content).text_content())

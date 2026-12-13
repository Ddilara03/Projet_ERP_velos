from base64 import b64decode
from datetime import datetime, timedelta
from urllib.parse import urlencode

import pytz

from odoo import _, fields, http
from odoo.exceptions import ValidationError
from odoo.http import request
from odoo.tools.mimetypes import guess_mimetype
from odoo.tools.misc import format_amount


class VeloRentalWebsite(http.Controller):
    def _rates(self):
        website = request.website
        return request.env["velo.rental.rate"].sudo().search([
            ("website_id", "=", website.id), ("company_id", "=", website.company_id.id),
            ("warehouse_id.active", "=", True),
        ], order="id")

    def _period(self, rate, start, end):
        timezone = pytz.timezone(rate.timezone)
        try:
            start, end = [
                timezone.localize(datetime.strptime(value, "%Y-%m-%dT%H:%M"), is_dst=None)
                .astimezone(pytz.UTC).replace(tzinfo=None)
                for value in (start, end)
            ]
        except (ValueError, pytz.InvalidTimeError):
            raise ValidationError(_("Vérifiez les dates et heures du magasin.")) from None
        if start < fields.Datetime.now() or end <= start or end - start > timedelta(days=366):
            raise ValidationError(_("Choisissez un départ futur et une durée maximale de 366 jours."))
        return start, end

    def _selected_rate(self, rates, warehouse):
        return rates.filtered(lambda rate: str(rate.warehouse_id.id) == str(warehouse))[:1]

    def _catalog_bikes(self, rate):
        return request.env["velo.rental"].sudo()._stock_bikes(rate.warehouse_id).filtered(
            lambda bike: bike.product_id.rental_web_visible,
        )

    @http.route("/location-velos/photo/<int:product_id>", type="http", auth="public", website=True, methods=["GET"])
    def rental_photo(self, product_id):
        product = request.env["product.product"].sudo().browse()
        for rate in self._rates():
            product = self._catalog_bikes(rate).product_id.filtered(lambda item: item.id == product_id)
            if product:
                break
        if not product or not product.image_512:
            return request.not_found()
        content = b64decode(product.image_512)
        mimetype = guess_mimetype(content)
        if not mimetype.startswith("image/"):
            return request.not_found()
        return request.make_response(content, headers=[
            ("Content-Type", mimetype), ("Cache-Control", "public, max-age=300"),
            ("X-Content-Type-Options", "nosniff"),
        ])

    @http.route("/location-velos", type="http", auth="public", website=True, methods=["GET"])
    def rental_page(self, magasin="", debut="", fin="", **kwargs):
        rates = self._rates()
        rate = self._selected_rate(rates, magasin) if magasin else rates[:1]
        rental = request.env["velo.rental"].sudo()
        bikes = self._catalog_bikes(rate) if rate else request.env["stock.lot"]
        days = None
        start = end = None
        error = ""
        is_visitor = request.env.user._is_public()
        customer = False if is_visitor else request.env.user.partner_id.sudo()
        if rate and (debut or fin):
            try:
                start, end = self._period(rate, debut, fin)
                bikes -= rental._blocked_bikes(bikes, start, end).lot_id
                days, _price = rate._quote(start, end)
            except ValidationError as exc:
                error = str(exc)

        def money(amount):
            return format_amount(request.env, amount, rate.currency_id) if rate else ""

        def display_price(bike):
            if days:
                _days, price = rate._quote(start, end, bike.product_id)
            else:
                price = rate.currency_id.round(rate.day_price * bike.product_id.rental_price_factor)
            amounts = rental._service_price(rate.rental_product_id, price, rate.company_id, rate.currency_id, customer)
            return {
                "amount": money(amounts["total"]),
                "label": _("TTC") if amounts["taxes_configured"] else _("HT"),
            }

        return request.render("velo_location.website_rental", {
            "rates": rates, "rate": rate, "bikes": bikes, "error": error, "debut": debut, "fin": fin,
            "days": days, "display_price": display_price, "money": money,
            "is_visitor": is_visitor,
            "is_staff": request.env.user._is_internal(),
            "login_path": "/web/login?" + urlencode({
                "redirect": "/location-velos?" + urlencode({"magasin": magasin, "debut": debut, "fin": fin}),
            }),
        })

    @http.route("/location-velos/reserver", type="http", auth="user", website=True, methods=["POST"])
    def rental_book(self, magasin="", debut="", fin="", velo="", **kwargs):
        rate = self._selected_rate(self._rates(), magasin)
        try:
            if not rate or not velo.isascii() or not velo.isdecimal() or len(velo) > 10:
                raise ValidationError(_("Choisissez un magasin et un vélo dans la liste."))
            start, end = self._period(rate, debut, fin)
            with request.env.cr.savepoint():
                rental = request.env["velo.rental"].sudo().with_company(rate.company_id)
                lots = self._catalog_bikes(rate)
                if int(velo) not in lots.ids:
                    raise ValidationError(_("Le vélo choisi n'est plus disponible dans ce magasin."))
                booking = rental.create({
                    "partner_id": request.env.user.partner_id.id, "lot_id": int(velo),
                    "warehouse_id": rate.warehouse_id.id, "company_id": rate.company_id.id,
                    "date_start": start, "date_end": end, "channel": "web",
                })
                booking.action_confirm()
        except ValidationError as exc:
            return request.render("velo_location.website_rental_result", {
                "error": str(exc), "return_path": "/location-velos?" + urlencode({
                    "magasin": magasin, "debut": debut, "fin": fin,
                }),
            }, status=409)
        price = booking._service_price(
            booking.rental_product_id, booking.rental_price, booking.company_id, booking.currency_id, booking.partner_id,
        )
        return request.render("velo_location.website_rental_result", {
            "booking": booking, "rate": rate,
            "price": format_amount(request.env, price["total"], booking.currency_id),
            "tax_label": _("TTC") if price["taxes_configured"] else _("HT"),
            "deposit": format_amount(request.env, booking.deposit_amount, booking.currency_id),
            "return_path": "/location-velos",
        })

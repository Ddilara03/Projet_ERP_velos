from datetime import datetime, timedelta
from urllib.parse import urlencode

import pytz

from odoo import _, fields, http
from odoo.exceptions import ValidationError
from odoo.http import request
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

    @http.route("/location-velos", type="http", auth="public", website=True, methods=["GET"])
    def rental_page(self, magasin="", debut="", fin="", **kwargs):
        rates = self._rates()
        rate = self._selected_rate(rates, magasin) if magasin else rates[:1]
        rental = request.env["velo.rental"].sudo()
        bikes = rental._stock_bikes(rate.warehouse_id).sudo() if rate else request.env["stock.lot"]
        days = None
        price_label = ""
        error = ""
        if rate and (debut or fin):
            try:
                start, end = self._period(rate, debut, fin)
                bikes -= rental._blocked_bikes(bikes, start, end).lot_id
                days, price = rate._quote(start, end)
                price_label = format_amount(request.env, price, rate.currency_id)
            except ValidationError as exc:
                error = str(exc)
        def money(amount):
            return format_amount(request.env, amount, rate.currency_id) if rate else ""

        return request.render("velo_location.website_rental", {
            "rates": rates, "rate": rate, "bikes": bikes, "error": error, "debut": debut, "fin": fin,
            "days": days, "price_label": price_label, "money": money,
            "is_visitor": request.env.user._is_public(),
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
                lots = rental._stock_bikes(rate.warehouse_id)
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
        return request.render("velo_location.website_rental_result", {
            "booking": booking, "rate": rate, "price": format_amount(request.env, booking.rental_price, rate.currency_id),
            "deposit": format_amount(request.env, booking.deposit_amount, rate.currency_id),
            "return_path": "/location-velos",
        })

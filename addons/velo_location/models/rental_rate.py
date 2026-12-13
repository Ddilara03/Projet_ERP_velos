from math import ceil

import pytz

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class VeloRentalRate(models.Model):
    _name = "velo.rental.rate"
    _description = "Tarifs de location par magasin"
    _rec_name = "warehouse_id"
    _check_company_auto = True

    warehouse_id = fields.Many2one("stock.warehouse", string="Magasin", required=True, ondelete="cascade")
    company_id = fields.Many2one(related="warehouse_id.company_id", store=True)
    storefront_currency_id = fields.Many2one(
        "res.currency", string="Devise de la location",
        help="Si ce champ est vide, la location utilise la devise de la société.",
    )
    currency_id = fields.Many2one("res.currency", compute="_compute_currency")
    storefront_name = fields.Char(
        "Nom affiché sur le site", help="Si ce champ est vide, le site affiche le nom du magasin dans Inventaire.",
    )
    day_price = fields.Monetary("Jour", required=True)
    week_price = fields.Monetary("Semaine", required=True)
    month_price = fields.Monetary("30 jours", required=True)
    deposit_amount = fields.Monetary("Caution", required=True)
    rental_product_id = fields.Many2one(
        "product.product", string="Service pour la facture de location",
        domain="[('type', '=', 'service')]", required=True, check_company=True,
    )
    damage_product_id = fields.Many2one(
        "product.product", string="Service pour la facture des dégâts",
        domain="[('type', '=', 'service')]", required=True, check_company=True,
    )
    website_id = fields.Many2one(
        "website", string="Site de réservation", check_company=True,
        help="Avec un site sélectionné, le magasin apparaît dans la réservation en ligne.",
    )
    timezone = fields.Selection(
        [(tz, tz) for tz in pytz.common_timezones], string="Fuseau horaire du magasin",
        default="Europe/Brussels", required=True,
    )

    _warehouse_unique = models.Constraint("UNIQUE(warehouse_id)", "Un magasin ne peut avoir qu'une grille tarifaire.")

    @api.depends("storefront_currency_id", "company_id.currency_id")
    def _compute_currency(self):
        for rate in self:
            rate.currency_id = rate.storefront_currency_id or rate.company_id.currency_id

    @api.constrains("day_price", "week_price", "month_price", "deposit_amount")
    def _check_amounts(self):
        for rate in self:
            if not (0 < rate.day_price <= rate.week_price <= rate.month_price
                    and rate.week_price <= 7 * rate.day_price
                    and rate.month_price <= 4 * rate.week_price + 2 * rate.day_price
                    and rate.deposit_amount >= 0):
                raise ValidationError(_(
                    "Vérifiez les tarifs dégressifs. Les prix doivent être positifs, et la caution doit être positive ou nulle."
                ))

    def _quote(self, start, end, product=None):
        self.ensure_one()
        days = max(1, ceil((end - start).total_seconds() / 86400))
        quotes = []
        for months in range(ceil(days / 30) + 1):
            remaining_days = max(0, days - 30 * months)
            weeks, extra_days = divmod(remaining_days, 7)
            partial = min(extra_days * self.day_price, self.week_price)
            quotes.append(months * self.month_price + weeks * self.week_price + partial)
        factor = product.rental_price_factor if product else 1.0
        return days, self.currency_id.round(min(quotes) * factor)

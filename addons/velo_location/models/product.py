from odoo import fields, models


class ProductTemplate(models.Model):
    _inherit = "product.template"

    rental_web_visible = fields.Boolean("Afficher dans le catalogue de location", copy=False)
    rental_family = fields.Char("Type de vélo")
    rental_features = fields.Char("Caractéristiques affichées")
    rental_summary = fields.Char("Présentation pour la location")
    rental_price_factor = fields.Float("Coefficient de location", default=1.0, required=True)

    _rental_price_factor_positive = models.Constraint(
        "CHECK(rental_price_factor > 0)",
        "Le coefficient de location doit être supérieur à zéro.",
    )

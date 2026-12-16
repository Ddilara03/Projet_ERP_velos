from odoo import fields, models


class Answer(models.Model):
    _inherit = "survey.user_input"

    bike_sale_id = fields.Many2one("sale.order", copy=False, index=True, ondelete="set null")
    bike_pos_id = fields.Many2one("pos.order", copy=False, index=True, ondelete="set null")
    _sale_once = models.Constraint("UNIQUE(bike_sale_id)", "Invitation déjà créée.")
    _pos_once = models.Constraint("UNIQUE(bike_pos_id)", "Invitation déjà créée.")


def prepare_feedback(order, field):
    # Local invitations only. Never send an email or put tokens in chatter.
    if not order.partner_id or order.amount_total <= 0:
        return
    survey = order.env.ref("velo_feedback.after_sale", raise_if_not_found=False)
    if not survey or not survey.sudo().active:
        return
    answers = order.env["survey.user_input"].sudo()
    if not answers.search_count([(field, "=", order.id)]):
        answers.create({
            "survey_id": survey.id, field: order.id,
            "partner_id": order.partner_id.id,
            "email": order.partner_id.email or "",
        })


class Sale(models.Model):
    _inherit = "sale.order"

    def action_confirm(self):
        result = super().action_confirm()
        for order in self.filtered(lambda rec: rec.state == "sale"):
            prepare_feedback(order, "bike_sale_id")
        return result


class PointOfSale(models.Model):
    _inherit = "pos.order"

    def action_pos_order_paid(self):
        result = super().action_pos_order_paid()
        for order in self.filtered(lambda rec: rec.state in ("paid", "done", "invoiced")):
            prepare_feedback(order, "bike_pos_id")
        return result

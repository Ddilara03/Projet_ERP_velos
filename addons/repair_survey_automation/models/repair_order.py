from odoo import fields, models


class SurveyUserInput(models.Model):
    _inherit = "survey.user_input"

    repair_order_id = fields.Many2one(
        "repair.order", string="Réparation", index=True, copy=False, ondelete="set null"
    )


class RepairOrder(models.Model):
    _inherit = "repair.order"

    def write(self, vals):
        result = super().write(vals)
        if vals.get("state") == "done":
            for repair in self:
                repair._create_repair_survey_invitation()
        return result

    def _create_repair_survey_invitation(self):
        self.ensure_one()
        survey = self.env["survey.survey"].sudo().search(
            [("title", "=", "Satisfaction après réparation vélo")], limit=1
        )
        if not survey:
            return

        UserInput = self.env["survey.user_input"].sudo()
        if UserInput.search([("repair_order_id", "=", self.id)], limit=1):
            return

        values = {"survey_id": survey.id, "repair_order_id": self.id}
        if self.partner_id:
            values.update({"partner_id": self.partner_id.id, "email": self.partner_id.email or ""})
        invitation = UserInput.create(values)
        url = invitation.get_start_url()
        self.message_post(
            body="Enquête de satisfaction prête après réparation. Lien de réponse : %s" % url,
            subtype_xmlid="mail.mt_note",
        )

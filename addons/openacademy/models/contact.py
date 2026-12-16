# These tools let us describe the information that Odoo keeps for us.
from odoo import fields, models


# A contact is a person, such as a teacher or a student.
class OpenAcademyContact(models.Model):
    # Give this kind of thing a name Odoo can use everywhere.
    _name = "openacademy.contact"
    _description = "Academy Contact"
    _order = "name"

    # Every person needs a name.
    name = fields.Char(string="Name", required=True, index=True)

    # Optional picture and ways to contact this person.
    photo = fields.Image(string="Photo", max_width=1024, max_height=1024)
    birthday_date = fields.Date(string="Date of Birth")
    email = fields.Char(string="Email")
    phone = fields.Char(string="Phone")

    # Sessions where this person is a participant.
    session_ids = fields.Many2many(
        "openacademy.session",
        relation="openacademy_session_contact_rel",
        column1="contact_id",
        column2="session_id",
        string="Sessions as Participant",
    )

    # Sessions where this person is the teacher.
    teaching_session_ids = fields.One2many(
        "openacademy.session", "teacher_id", string="Sessions as Teacher"
    )

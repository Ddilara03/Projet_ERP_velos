# These tools let us describe the information that Odoo keeps for us.
from odoo import fields, models


# One course is something students can learn, like maths or art.
class OpenAcademyCourse(models.Model):
    # Give this kind of thing a name Odoo can use everywhere.
    _name = "openacademy.course"
    _description = "Academy Course"
    _order = "name"

    # The course needs a name so we can find it in a list.
    name = fields.Char(string="Course Name", required=True, index=True)

    # A longer note about what the course teaches.
    description = fields.Text(string="Description")

    # Pick one of these three levels; new courses start at Basic.
    level = fields.Selection(
        [
            ("basic", "Basic"),
            ("intermediate", "Intermediate"),
            ("advanced", "Advanced"),
        ],
        string="Course Level",
        default="basic",
        required=True,
    )

    # The person looking after this course. It can be left empty.
    responsible_id = fields.Many2one(
        "openacademy.contact",
        string="Course Responsible",
        ondelete="set null",
    )

    # All the sessions that belong to this course.
    session_ids = fields.One2many(
        "openacademy.session", "course_id", string="Sessions"
    )

    # Odoo fills this in by counting the sessions above.
    session_count = fields.Integer(string="Sessions", compute="_compute_session_count")

    # Count the sessions for each course.
    def _compute_session_count(self):
        for course in self:
            course.session_count = len(course.session_ids)

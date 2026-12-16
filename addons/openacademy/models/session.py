
# Odoo gives us the building blocks for saved information and automatic checks.
from odoo import api, fields, models
# This lets us show a friendly message when someone enters something impossible.
from odoo.exceptions import ValidationError


# A session is one meeting for a course, on particular days.
class OpenAcademySession(models.Model):
    # Give every session its own kind of page and saved table.
    _name = "openacademy.session"
    _description = "Academy Session"
    _order = "date_start desc, name"

    # Two sessions are never allowed to have the same name.
    _name_unique = models.Constraint(
        "UNIQUE(name)",
        "The session name must be unique.",
    )

    # The title is required so sessions can be told apart.
    name = fields.Char(string="Title", required=True, index=True)

    # A place to write extra details about this session.
    description = fields.Text(string="Description")

    # When the session begins and ends, and how much it costs.
    date_start = fields.Date(string="Start Date", required=True)
    date_stop = fields.Date(string="End Date", required=True)
    rate = fields.Float(string="Fee", digits=(10, 2), default=0.0)

    # A session starts as a draft and can move through these steps.
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("confirm", "Confirmed"),
            ("done", "Done"),
            ("cancel", "Cancelled"),
        ],
        string="Status",
        default="draft",
        readonly=True,
        required=True,
    )

    # The course for this session must be chosen.
    course_id = fields.Many2one(
        "openacademy.course",
        string="Course",
        required=True,
        ondelete="cascade",
    )

    # Show the course's level here, so we do not have to enter it twice.
    course_level = fields.Selection(
        related="course_id.level",
        string="Course Level",
        store=True,
        readonly=True,
    )

    # The teacher is a contact. If that person is removed, this can be blank.
    teacher_id = fields.Many2one(
        "openacademy.contact",
        string="Teacher",
        ondelete="set null",
    )

    # Many people can join, and each person can join many sessions.
    student_ids = fields.Many2many(
        "openacademy.contact",
        relation="openacademy_session_contact_rel",
        column1="session_id",
        column2="contact_id",
        string="Participants",
    )

    # Odoo works out the number of people in the list above.
    participant_count = fields.Integer(
        string="Participants",
        compute="_compute_participant_count",
    )

    # Count the people who joined this session.
    @api.depends("student_ids")
    def _compute_participant_count(self):
        for session in self:
            session.participant_count = len(session.student_ids)

    # Do not let the same course start two sessions on the same day.
    @api.constrains("course_id", "date_start")
    def _check_unique_course_date(self):
        for session in self:
            if session.course_id and session.date_start:
                # Look for another session with the same course and start day.
                duplicate = self.search([
                    ("id", "!=", session.id),
                    ("course_id", "=", session.course_id.id),
                    ("date_start", "=", session.date_start),
                ], limit=1)

                if duplicate:
                    # Stop saving and tell the person what needs to be fixed.
                    raise ValidationError(
                        "Two sessions can't start at the same date"
                    )

    # The end day cannot come before the start day.
    @api.constrains("date_start", "date_stop")
    def _check_dates(self):
        for session in self:
            if (
                session.date_start
                and session.date_stop
                and session.date_stop < session.date_start
            ):
                raise ValidationError(
                    "The end date must be on or after the start date."
                )

    # A session cannot cost less than zero.
    @api.constrains("rate")
    def _check_rate(self):
        for session in self:
            if session.rate < 0:
                raise ValidationError(
                    "The session fee cannot be negative."
                )

    # These four small actions are used by the buttons on the session page.
    def action_confirm(self):
        self.write({"state": "confirm"})
        return True

    def action_done(self):
        self.write({"state": "done"})
        return True

    def action_cancel(self):
        self.write({"state": "cancel"})
        return True

    def action_set_draft(self):
        self.write({"state": "draft"})
        return True

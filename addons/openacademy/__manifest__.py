# This small list is the label on the app box and the app's basic information.
{
    "name": "Open Academy",
    "summary": "Manage courses, training sessions, teachers and participants",
    "description": "A training management application for courses, sessions, contacts, teachers and students.",
    "author": "HELB - Open Academy",
    "website": "https://www.helb-prigogine.be",
    "category": "Education",
    # These say which edition this is and what rules the code follows.
    "version": "19.0.1.0.0",
    "license": "LGPL-3",

    # OpenAcademy needs Odoo's basic app before it can work.
    "depends": ["base"],

    # These files give Odoo the access rules and the pages to show.
    "data": [
        "security/ir.model.access.csv",
        "views/session.xml",
    ],

    # Let Odoo show this app in the app menu and allow it to be installed.
    "application": True,
    "installable": True,
}

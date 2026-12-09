{
    "name": "Vélos — location (prototype)",
    "summary": "Réservation et contrôle des vélos loués",
    "version": "19.0.1.0.0",
    "category": "Services",
    "license": "LGPL-3",
    "depends": ["stock"],
    "data": [
        "security/groups.xml",
        "security/ir.model.access.csv",
        "views/stock_lot_views.xml",
        "views/rental_views.xml",
    ],
    "application": True,
    "installable": True,
}

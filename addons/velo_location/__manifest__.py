{
    "name": "Location de vélos",
    "summary": "Réservation au comptoir et sur le site, stock, retour et facturation",
    "version": "19.0.3.0.0",
    "category": "Services",
    "license": "LGPL-3",
    "depends": ["stock", "website", "account"],
    "data": [
        "security/groups.xml",
        "security/ir.model.access.csv",
        "security/company_rules.xml",
        "views/stock_lot_views.xml",
        "views/rental_views.xml",
        "views/rental_rate_views.xml",
        "views/rental_report_views.xml",
        "views/rental_product_views.xml",
        "views/website_rental_templates.xml",
    ],
    "assets": {
        "web.assets_frontend": ["velo_location/static/src/css/rental_storefront.css"],
    },
    "application": True,
    "installable": True,
}

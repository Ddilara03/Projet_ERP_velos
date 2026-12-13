"""Install the rental storefront catalog from an Odoo shell."""
from base64 import b64encode

from odoo.tools.misc import file_open


company = env.company
warehouse = env["stock.warehouse"].search([("company_id", "=", company.id), ("code", "=", "PIL")])
if not warehouse:
    warehouse = env["stock.warehouse"].create({
        "name": "Magasin pilote", "code": "PIL", "company_id": company.id,
    })
warehouse.ensure_one()
website = env["website"].search([("company_id", "=", company.id)], limit=1)
if not website:
    raise ValueError("Configurez d'abord le site Web de la société.")

products = env["product.product"]
services = {}
for code, name in (
    ("RNT-LOCATION", "Location de vélo"),
    ("RNT-REPARATION", "Remise en état du vélo"),
):
    service = products.search([("default_code", "=", code), ("company_id", "=", company.id)], limit=1)
    if not service:
        service = products.create({
            "default_code": code, "name": name, "type": "service", "company_id": company.id, "purchase_ok": False,
        })
    services[code] = service

currency = env.ref("base.EUR").with_context(active_test=False)
if not currency.active:
    currency.active = True
rate_values = {
    "website_id": website.id,
    "storefront_name": "Bruxelles",
    "storefront_currency_id": currency.id,
    "rental_product_id": services["RNT-LOCATION"].id,
    "damage_product_id": services["RNT-REPARATION"].id,
}
rates = env["velo.rental.rate"]
rate = rates.search([("warehouse_id", "=", warehouse.id)])
if rate:
    rate.write(rate_values)
else:
    rate = rates.create(dict(
        rate_values, warehouse_id=warehouse.id, day_price=25, week_price=100, month_price=300, deposit_amount=100,
    ))

catalog = (
    ("ECH-CITE-01", "Cité 7", "Vélo de ville", "city", 1.0,
     "Une position droite et un cadre bas pour les trajets quotidiens.",
     "Cadre bas · 7 vitesses · Porte-bagages"),
    ("ECH-GRAVEL-01", "Traverse Gravel", "Gravel", "gravel", 1.28,
     "Un vélo polyvalent pour passer de l’asphalte aux chemins de campagne.",
     "Cintre route · Pneus mixtes · Freins à disque"),
    ("ECH-VOLT-01", "Horizon Électrique", "Vélo électrique", "electric", 1.68,
     "Une assistance électrique pour les côtes et les sorties plus longues.",
     "Cadre ouvert · Batterie intégrée · Porte-bagages"),
)
lot_model = env["stock.lot"]
quants = env["stock.quant"].with_company(company)
for code, name, family, image, price_factor, summary, features in catalog:
    product = products.search([("default_code", "=", code), ("company_id", "=", company.id)], limit=1)
    with file_open(f"velo_location/static/src/img/rental-{image}.webp", "rb") as photo:
        values = {
            "name": name, "rental_web_visible": True, "rental_family": family,
            "rental_summary": summary, "rental_features": features,
            "rental_price_factor": price_factor, "image_1920": b64encode(photo.read()),
        }
    if not product:
        product = products.create(dict(
            values, default_code=code, company_id=company.id, is_storable=True, tracking="serial", sale_ok=False,
        ))
    lot = lot_model.search([("name", "=", code), ("company_id", "=", company.id)])
    if not lot:
        lot = lot_model.create({
            "name": code, "product_id": product.id, "company_id": company.id,
            "bike_use": "rental", "bike_condition": "new",
        })
        counted = quants.with_context(inventory_mode=True).create({
            "product_id": product.id, "lot_id": lot.id, "location_id": warehouse.lot_stock_id.id,
            "inventory_quantity": 1,
        })
        counted.with_context(inventory_name="Parc de location Échappée Vélo").action_apply_inventory()
    assert product.rental_web_visible and product.image_512
    print(f"CATALOGUE {name} | {lot.name} | {currency.name} {rate.day_price * product.rental_price_factor:.2f}/jour")

menus = env["website.menu"]
if not menus.search_count([("website_id", "=", website.id), ("url", "=", "/location-velos")]):
    menus.create({
        "name": "Louer un vélo", "url": "/location-velos", "website_id": website.id,
        "parent_id": website.menu_id.id, "sequence": 30,
    })
if website.name == "My Website":
    website.name = "Échappée Vélo"
    if "homepage_url" in website._fields and website.homepage_url in (False, "/"):
        website.homepage_url = "/location-velos"

env.cr.commit()
print(f"SITE /location-velos | magasin={rate.storefront_name} | devise={rate.currency_id.name}")

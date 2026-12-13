"""Prepare the local rental demo from an Odoo shell, after the module upgrade."""
from datetime import timedelta

from odoo import fields


company = env.company
warehouse = env["stock.warehouse"].search([("company_id", "=", company.id), ("code", "=", "PIL")])
if not warehouse:
    warehouse = env["stock.warehouse"].create({
        "name": "Magasin pilote", "code": "PIL", "company_id": company.id,
    })
warehouse.ensure_one()
website = env["website"].search([("company_id", "=", company.id)], limit=1)
if not website:
    raise ValueError("Configurez d'abord un site Web pour cette société.")

if not env["account.journal"].search_count([("company_id", "=", company.id), ("type", "=", "sale")]):
    env["account.chart.template"].try_loading("be", company)
if not env["account.journal"].search_count([("company_id", "=", company.id), ("type", "=", "sale")]):
    raise ValueError("Configurez un journal de ventes pour la facturation de démo.")

products = env["product.product"]
services = []
for code, name in (
    ("RNT-DEMO-SERVICE", "Location de vélo — démo"),
    ("RNT-DEMO-DEGATS", "Dégâts de location — démo"),
):
    service = products.search([("default_code", "=", code), ("company_id", "=", company.id)], limit=1)
    if not service:
        service = products.create({
            "default_code": code, "name": name, "type": "service", "company_id": company.id, "purchase_ok": False,
        })
    services.append(service)

rate = env["velo.rental.rate"].search([("warehouse_id", "=", warehouse.id)])
if not rate:
    rate = env["velo.rental.rate"].create({
        "warehouse_id": warehouse.id, "website_id": website.id, "timezone": "Europe/Brussels",
        "day_price": 25, "week_price": 100, "month_price": 300, "deposit_amount": 100,
        "rental_product_id": services[0].id, "damage_product_id": services[1].id,
    })
elif not rate.website_id:
    rate.website_id = website

menu = env["website.menu"]
if not menu.search_count([("website_id", "=", website.id), ("url", "=", "/location-velos")]):
    menu.create({
        "name": "Louer un vélo", "url": "/location-velos", "website_id": website.id,
        "parent_id": website.menu_id.id, "sequence": 30,
    })

lots = env["stock.lot"]
quant_model = env["stock.quant"].with_company(company)
demo_lots = []
for code, name in (
    ("VELO-DEMO-VILLE", "Vélo de ville — démo"),
    ("VELO-DEMO-VTC", "VTC balade — démo"),
):
    lot = lots.search([("name", "=", code), ("company_id", "=", company.id)])
    if not lot:
        product = products.create({
            "name": name, "default_code": code, "company_id": company.id,
            "is_storable": True, "tracking": "serial", "sale_ok": False,
        })
        lot = lots.create({
            "name": code, "product_id": product.id, "company_id": company.id,
            "bike_use": "rental", "bike_condition": "new",
        })
        quant = quant_model.with_context(inventory_mode=True).create({
            "product_id": product.id, "lot_id": lot.id, "location_id": warehouse.lot_stock_id.id,
            "inventory_quantity": 1,
        })
        quant.with_context(inventory_name="Parc de location de démonstration").action_apply_inventory()
    lot.ensure_one()
    demo_lots.append(lot)

partner_model = env["res.partner"]
bookings = env["velo.rental"]
for index, lot in enumerate(demo_lots, start=1):
    partner = partner_model.search([("ref", "=", f"RNT-DEMO-{index}")], limit=1)
    if not partner:
        partner = partner_model.create({"name": f"Client location démo {index}", "ref": f"RNT-DEMO-{index}"})
    booking = bookings.search([("partner_id", "=", partner.id), ("lot_id", "=", lot.id)], limit=1)
    if not booking:
        now = fields.Datetime.now()
        booking = bookings.create({
            "partner_id": partner.id, "lot_id": lot.id, "warehouse_id": warehouse.id, "company_id": company.id,
            "date_start": now - timedelta(minutes=5), "date_end": now + timedelta(hours=4),
        })
        booking.action_confirm()
        if booking.deposit_amount:
            booking.deposit_receipt_ref = f"RECU-DEMO-{index}"
            booking.action_receive_deposit()
        booking.departure_note = "Démo. État de départ conforme."
        booking.action_start()
        booking.return_note = "Démo. Frein arrière à vérifier." if index == 2 else "Démo. Retour en bon état."
        booking.action_return()
        if index == 2:
            booking.damage_amount = 35
            booking.damage_note = "Réparation simulée du frein arrière"
            booking.inspection_note = "Démo. Passage en entretien."
            booking.action_request_maintenance()
            booking.action_maintenance_done()
        booking.inspection_note = "Démo. Contrôle validé."
        booking.action_approve_inspection()
        if booking.deposit_received_at:
            booking.deposit_return_ref = f"RESTITUTION-DEMO-{index}"
            booking.action_return_deposit()
        booking.action_invoice()

    assert booking.state == "done" and booking.invoice_id
    print(f"LOCATION {booking.name} id={booking.id} vélo={lot.name} facture={booking.invoice_id.id} état={booking.invoice_id.state}")

for lot in demo_lots:
    assert bookings._stock_bikes(warehouse, lot)

env.cr.commit()
print(f"SITE /location-velos | magasin={warehouse.name} | tarifs={rate.day_price}/{rate.week_price}/{rate.month_price} | caution={rate.deposit_amount}")

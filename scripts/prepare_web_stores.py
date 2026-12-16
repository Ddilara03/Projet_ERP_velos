"""Run after prepare_rental_catalog.py in an Odoo shell on a demo database."""
from base64 import b64encode
from odoo.tools.misc import file_open

company = env.company
pilot = env['stock.warehouse'].search([('company_id', '=', company.id), ('code', '=', 'PIL')], limit=1)
if not pilot:
    raise ValueError('Exécutez prepare_rental_catalog.py en premier.')
base_rate = env['velo.rental.rate'].search([('warehouse_id', '=', pilot.id)], limit=1)
if not base_rate or not base_rate.website_id:
    raise ValueError('Configurez le tarif et le site du magasin pilote.')
products = env['product.product']
product = products.search([('default_code', '=', 'ECH-URBAIN-DEMO'), ('company_id', '=', company.id)], limit=1)
if not product:
    with file_open('velo_location/static/src/img/rental-city.webp', 'rb') as photo:
        image = b64encode(photo.read())
    product = products.create({
        'name': 'Vélo urbain assemblé', 'default_code': 'ECH-URBAIN-DEMO',
        'company_id': company.id, 'is_storable': True, 'tracking': 'serial',
        'sale_ok': False, 'rental_web_visible': True, 'rental_family': 'Ville',
        'rental_summary': 'Vélo assemblé et transféré au magasin pilote.',
        'rental_features': 'Cadre acier · Roues 28 pouces', 'image_1920': image,
    })
for index in range(1, 11):
    code = f'M{index:02d}'
    name = 'Magasin 01 - Pilote' if index == 1 else f'Magasin {index:02d}'
    warehouse = env['stock.warehouse'].search([('company_id', '=', company.id), ('code', '=', code)], limit=1)
    if not warehouse:
        warehouse = env['stock.warehouse'].create({'name': name, 'code': code, 'company_id': company.id})
    rate = env['velo.rental.rate'].search([('warehouse_id', '=', warehouse.id)], limit=1)
    if not rate:
        env['velo.rental.rate'].create({
            'warehouse_id': warehouse.id, 'website_id': base_rate.website_id.id,
            'storefront_name': name, 'storefront_currency_id': base_rate.currency_id.id,
            'day_price': base_rate.day_price, 'week_price': base_rate.week_price,
            'month_price': base_rate.month_price, 'deposit_amount': base_rate.deposit_amount,
            'timezone': base_rate.timezone, 'rental_product_id': base_rate.rental_product_id.id,
            'damage_product_id': base_rate.damage_product_id.id,
        })
    serial = f'WEB-DEMO-{code}-LOC'
    lot = env['stock.lot'].search([('name', '=', serial), ('company_id', '=', company.id)], limit=1)
    if not lot:
        lot = env['stock.lot'].create({'name': serial, 'product_id': product.id, 'company_id': company.id,
                                       'bike_use': 'rental', 'bike_condition': 'new'})
        quant = env['stock.quant'].with_company(company).with_context(inventory_mode=True).create({
            'product_id': product.id, 'lot_id': lot.id, 'location_id': warehouse.lot_stock_id.id,
            'inventory_quantity': 1,
        })
        quant.with_context(inventory_name='Parc web de démonstration').action_apply_inventory()
    print(name, serial)
env.cr.commit()
print('Catalogue accessible sur /location-velos')

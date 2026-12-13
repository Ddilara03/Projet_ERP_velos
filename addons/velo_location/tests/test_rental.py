from datetime import timedelta
from unittest.mock import patch

from odoo import fields
from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase


class TestRental(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.warehouse = cls.env["stock.warehouse"].search([("company_id", "=", cls.env.company.id)], limit=1)
        cls.product = cls.env["product.product"].create({
            "name": "Vélo test",
            "is_storable": True,
            "tracking": "serial",
        })
        cls.lot = cls.env["stock.lot"].create({
            "name": "VELO-TEST-001",
            "product_id": cls.product.id,
            "bike_use": "rental",
        })
        cls.partner = cls.env["res.partner"].create({"name": "Client test"})
        cls.env["stock.quant"]._update_available_quantity(
            cls.product, cls.warehouse.lot_stock_id, 1, lot_id=cls.lot,
        )
        service = cls.env["product.product"].create({"name": "Location test", "type": "service"})
        cls.rate = cls.env["velo.rental.rate"].create({
            "warehouse_id": cls.warehouse.id, "day_price": 25, "week_price": 100, "month_price": 300,
            "deposit_amount": 0, "rental_product_id": service.id, "damage_product_id": service.id,
        })

    def _rental(self, start, end):
        return self.env["velo.rental"].create({
            "partner_id": self.partner.id,
            "lot_id": self.lot.id,
            "warehouse_id": self.warehouse.id,
            "date_start": start,
            "date_end": end,
        })

    def test_overlapping_confirmed_rentals_are_rejected(self):
        first = self._rental("2026-12-10 09:00:00", "2026-12-12 09:00:00")
        first.action_confirm()
        second = self._rental("2026-12-11 09:00:00", "2026-12-13 09:00:00")
        self.assertNotIn(self.lot, second.available_lot_ids)
        with self.assertRaises(ValidationError):
            second.action_confirm()
        adjacent = self._rental("2026-12-12 09:00:00", "2026-12-14 09:00:00")
        self.assertIn(self.lot, adjacent.available_lot_ids)
        adjacent.action_confirm()
        self.assertEqual(adjacent.state, "confirmed")

    def test_return_needs_technician_inspection(self):
        now = fields.Datetime.now()
        start = now - timedelta(minutes=5)
        end = now + timedelta(days=1)
        rental = self._rental(start, end)
        rental.action_confirm()
        rental.departure_note = "Bon état"
        rental.action_start()
        rental.return_note = "Retour sans défaut apparent"
        rental.action_return()
        self.assertEqual(rental.state, "inspection")
        other = self._rental(start, end)
        with self.assertRaises(ValidationError):
            other.action_confirm()
        rental.inspection_note = "Frein à régler"
        rental.action_request_maintenance()
        self.assertIn("Frein à régler", rental.inspection_history)
        rental.action_maintenance_done()
        self.assertFalse(rental.inspection_note)
        rental.inspection_note = "Contrôle conforme"
        rental.action_approve_inspection()
        self.assertIn("Frein à régler", rental.inspection_history)
        self.assertIn("Contrôle conforme", rental.inspection_history)
        other.action_confirm()
        other.departure_note = "Bon état"
        other.action_start()
        self.assertEqual(other.state, "ongoing")

    def test_departure_before_planned_start_is_rejected(self):
        now = fields.Datetime.now()
        rental = self._rental(now + timedelta(days=20), now + timedelta(days=21))
        rental.action_confirm()
        rental.departure_note = "Bon état"
        with self.assertRaisesRegex(ValidationError, "période prévue"):
            rental.action_start()
        self.assertEqual(rental.state, "confirmed")
        self.assertFalse(rental.actual_departure)

    def test_sales_bike_cannot_be_reserved(self):
        self.lot.bike_use = "sale"
        rental = self._rental("2026-12-10 09:00:00", "2026-12-12 09:00:00")
        with self.assertRaises(ValidationError):
            rental.action_confirm()

    def test_move_changes_store_and_confirmed_rental_prevents_transfer(self):
        other_store = self.env["stock.warehouse"].create({"name": "Autre magasin", "code": "AST"})
        now = fields.Datetime.now()
        rental = self._rental(now + timedelta(days=1), now + timedelta(days=2))
        rental.warehouse_id = other_store
        with self.assertRaisesRegex(ValidationError, "stock du magasin"):
            rental.action_confirm()
        rental.warehouse_id = self.warehouse
        rental.action_confirm()
        move = self.env["stock.move"].create({
            "product_id": self.product.id,
            "product_uom_qty": 1,
            "product_uom": self.product.uom_id.id,
            "location_id": self.warehouse.lot_stock_id.id,
            "location_dest_id": other_store.lot_stock_id.id,
        })
        move._action_confirm()
        self.env["stock.move.line"].create({
            "move_id": move.id, "product_id": self.product.id, "product_uom_id": self.product.uom_id.id,
            "lot_id": self.lot.id, "location_id": move.location_id.id, "location_dest_id": move.location_dest_id.id,
            "quantity": 1, "picked": True,
        })
        with self.assertRaisesRegex(ValidationError, "doit rester affecté"), self.env.cr.savepoint():
            move._action_done()
        rental.action_cancel()
        move._action_done()
        self.assertNotIn(self.lot, rental._stock_bikes(self.warehouse))
        self.assertIn(self.lot, rental._stock_bikes(other_store))

    def test_price_snapshot_and_deposit(self):
        self.rate.deposit_amount = 100
        now = fields.Datetime.now()
        rental = self._rental(now - timedelta(minutes=5), now + timedelta(days=6))
        rental.action_confirm()
        self.assertEqual((rental.billed_days, rental.rental_price, rental.deposit_amount), (7, 100, 100))
        self.rate.deposit_amount = 200
        self.assertEqual(rental.deposit_amount, 100)
        rental.departure_note = "Bon état"
        with self.assertRaisesRegex(ValidationError, "réception de la caution"):
            rental.action_start()
        rental.deposit_receipt_ref = "Reçu test"
        rental.action_receive_deposit()
        rental.action_start()
        with self.assertRaises(ValidationError):
            rental.action_return_deposit()
        rental.return_note = "Bon état"
        rental.action_return()
        rental.inspection_note = "Conforme"
        rental.action_approve_inspection()
        rental.deposit_return_ref = "Restitution test"
        rental.action_return_deposit()
        self.assertTrue(rental.deposit_returned_at)

    def test_occupancy_uses_actual_hours_in_selected_period(self):
        now = fields.Datetime.now()
        start = now - timedelta(hours=4)
        rental = self._rental(start, now)
        rental.action_confirm()
        rental.departure_note = "Bon état"
        with patch.object(fields.Datetime, "now", return_value=start + timedelta(hours=1)):
            rental.action_start()
        rental.return_note = "Bon état"
        with patch.object(fields.Datetime, "now", return_value=start + timedelta(hours=2)):
            rental.action_return()
        report = self.env["velo.rental.report"].create({
            "warehouse_id": self.warehouse.id, "date_start": start, "date_end": now,
        })
        report.action_compute()
        self.assertEqual((report.bike_count, report.rented_hours, report.occupancy), (1, 1, 25))

    def test_tax_included_price_keeps_grid_amount_as_subtotal(self):
        tax = self.env["account.tax"].create({
            "name": "Taxe de test",
            "type_tax_use": "sale",
            "amount_type": "percent",
            "amount": 20,
            "price_include_override": "tax_included",
        })
        service = self.rate.rental_product_id
        service.taxes_id = tax
        price = self.env["velo.rental"]._service_price(
            service, 25, self.env.company, self.rate.currency_id, self.partner,
        )
        self.assertEqual((price["total"], price["invoice_unit"], price["tax_ids"]), (30, 30, tax.ids))
        invoice_amounts = tax.compute_all(price["invoice_unit"], currency=self.rate.currency_id)
        self.assertEqual((invoice_amounts["total_excluded"], invoice_amounts["total_included"]), (25, 30))

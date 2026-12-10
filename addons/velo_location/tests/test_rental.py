from datetime import timedelta

from odoo import fields
from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase


class TestRental(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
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

    def _rental(self, start, end):
        return self.env["velo.rental"].create({
            "partner_id": self.partner.id,
            "lot_id": self.lot.id,
            "date_start": start,
            "date_end": end,
        })

    def test_overlapping_confirmed_rentals_are_rejected(self):
        first = self._rental("2026-12-10 09:00:00", "2026-12-12 09:00:00")
        first.action_confirm()
        second = self._rental("2026-12-11 09:00:00", "2026-12-13 09:00:00")
        with self.assertRaises(ValidationError):
            second.action_confirm()
        adjacent = self._rental("2026-12-12 09:00:00", "2026-12-14 09:00:00")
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
        rental.inspection_note = "Contrôle conforme"
        rental.action_approve_inspection()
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

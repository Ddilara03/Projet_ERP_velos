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
        rental = self._rental("2026-12-10 09:00:00", "2026-12-12 09:00:00")
        rental.action_confirm()
        rental.departure_note = "Bon état"
        rental.action_start()
        other = self._rental("2026-12-13 09:00:00", "2026-12-14 09:00:00")
        other.action_confirm()
        rental.return_note = "Retour sans défaut apparent"
        rental.action_return()
        self.assertEqual(rental.state, "inspection")
        other.departure_note = "Bon état"
        with self.assertRaises(ValidationError):
            other.action_start()
        another = self._rental("2026-12-15 09:00:00", "2026-12-16 09:00:00")
        with self.assertRaises(ValidationError):
            another.action_confirm()
        rental.inspection_note = "Contrôle conforme"
        rental.action_approve_inspection()
        other.action_start()
        self.assertEqual(other.state, "ongoing")

    def test_sales_bike_cannot_be_reserved(self):
        self.lot.bike_use = "sale"
        rental = self._rental("2026-12-10 09:00:00", "2026-12-12 09:00:00")
        with self.assertRaises(ValidationError):
            rental.action_confirm()

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError


class VeloRental(models.Model):
    _name = "velo.rental"
    _description = "Location de vélo"
    _order = "date_start desc, id desc"
    _check_company_auto = True

    name = fields.Char(string="Référence", readonly=True, copy=False, default="Nouvelle location")
    partner_id = fields.Many2one("res.partner", string="Client", required=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company)
    warehouse_id = fields.Many2one("stock.warehouse", string="Magasin", check_company=True, ondelete="restrict")
    available_lot_ids = fields.Many2many("stock.lot", compute="_compute_available_lot_ids")
    lot_id = fields.Many2one("stock.lot", string="Vélo (numéro de série)", required=True, check_company=True)
    channel = fields.Selection([("counter", "Comptoir"), ("web", "Site web")], default="counter", required=True)
    date_start = fields.Datetime(string="Début prévu", required=True)
    date_end = fields.Datetime(string="Fin prévue", required=True)
    actual_departure = fields.Datetime(string="Départ réel", readonly=True, copy=False)
    actual_return = fields.Datetime(string="Retour réel", readonly=True, copy=False)
    departure_note = fields.Text(string="État au départ")
    return_note = fields.Text(string="État au retour")
    inspection_note = fields.Text(string="Conclusion du contrôle")
    inspection_history = fields.Text("Historique des contrôles", readonly=True, copy=False)
    rate_currency_id = fields.Many2one("res.currency", readonly=True, copy=False)
    currency_id = fields.Many2one("res.currency", compute="_compute_currency")
    billed_days = fields.Integer("Jours facturés", readonly=True, copy=False)
    rental_price = fields.Monetary("Prix de la location hors taxes", readonly=True, copy=False)
    rental_product_id = fields.Many2one("product.product", readonly=True, copy=False, check_company=True)
    damage_product_id = fields.Many2one("product.product", readonly=True, copy=False, check_company=True)
    damage_amount = fields.Monetary("Dégâts hors taxes", copy=False)
    damage_note = fields.Char("Motif des dégâts", copy=False)
    deposit_amount = fields.Monetary("Caution prévue", readonly=True, copy=False)
    deposit_received_at = fields.Datetime("Caution reçue le", readonly=True, copy=False)
    deposit_returned_at = fields.Datetime("Caution restituée le", readonly=True, copy=False)
    deposit_receipt_ref = fields.Char("Référence de réception", copy=False)
    deposit_return_ref = fields.Char("Référence de restitution", copy=False)
    invoice_id = fields.Many2one(
        "account.move", string="Facture", readonly=True, copy=False, check_company=True, ondelete="restrict",
        groups="account.group_account_invoice,account.group_account_readonly",
    )
    state = fields.Selection([
        ("draft", "Brouillon"),
        ("confirmed", "Confirmée"),
        ("ongoing", "En location"),
        ("inspection", "À contrôler"),
        ("maintenance", "Entretien"),
        ("done", "Terminée"),
        ("cancelled", "Annulée"),
    ], string="Statut", default="draft", required=True, readonly=True, copy=False)

    def _system_fields(self):
        return {
            "actual_departure", "actual_return", "billed_days", "rental_price", "deposit_amount",
            "deposit_received_at", "deposit_returned_at", "invoice_id", "rental_product_id",
            "damage_product_id", "rate_currency_id", "inspection_history",
        }

    @api.depends("rate_currency_id", "company_id.currency_id")
    def _compute_currency(self):
        for rental in self:
            rental.currency_id = rental.rate_currency_id or rental.company_id.currency_id

    @api.model_create_multi
    def create(self, vals_list):
        guarded = self._system_fields() | {"damage_amount", "damage_note", "deposit_return_ref", "deposit_receipt_ref"}
        for vals in vals_list:
            if guarded & vals.keys():
                raise ValidationError(_("Ces champs sont renseignés après la création de la réservation."))
            vals["state"] = "draft"
        context = {key: value for key, value in self.env.context.items()
                   if not (key.startswith("default_") and key[8:] in guarded)}
        rentals = super(VeloRental, self.with_context(context)).create(vals_list)
        for rental in rentals:
            rental.name = "LOC/%05d" % rental.id
        return rentals

    @api.constrains("date_start", "date_end")
    def _check_period(self):
        for rental in self:
            if rental.date_end <= rental.date_start:
                raise ValidationError(_("La fin doit être après le début de la location."))

    @api.onchange("warehouse_id")
    def _onchange_warehouse_id(self):
        if self.lot_id and self.lot_id not in self.available_lot_ids:
            self.lot_id = False

    @api.depends("warehouse_id", "company_id", "date_start", "date_end")
    def _compute_available_lot_ids(self):
        for rental in self:
            if not (rental.date_start and rental.date_end and rental.date_start < rental.date_end):
                rental.available_lot_ids = self.env["stock.lot"]
                continue
            lots = rental._stock_bikes(rental.warehouse_id)
            blocked = rental._blocked_bikes(lots, rental.date_start, rental.date_end, exclude_id=rental._origin.id)
            rental.available_lot_ids = lots - blocked.lot_id.with_env(lots.env)

    @api.model
    def _stock_bikes(self, warehouse, lot=None, require_free=True):
        if not warehouse:
            return self.env["stock.lot"]
        domain = [
            ("company_id", "=", warehouse.company_id.id),
            ("location_id", "child_of", warehouse.lot_stock_id.id),
            ("location_id.usage", "=", "internal"),
            ("lot_id.bike_use", "=", "rental"), ("product_id.tracking", "=", "serial"),
        ]
        if lot:
            domain.append(("lot_id", "=", lot.id))
        stock = {}
        for quant in self.env["stock.quant"].sudo().search(domain):
            quantity = quant.quantity - quant.reserved_quantity if require_free else quant.quantity
            stock[quant.lot_id.id] = stock.get(quant.lot_id.id, 0) + quantity
        return self.env["stock.lot"].browse([lot_id for lot_id, quantity in stock.items() if quantity >= 1])

    @api.model
    def _blocked_bikes(self, lots, start, end, exclude_id=False):
        now = fields.Datetime.now()
        return self.sudo().search([
            ("id", "!=", exclude_id), ("lot_id", "in", lots.ids), "|", "|",
            ("state", "in", ["inspection", "maintenance"]),
            "&", ("state", "=", "ongoing"), ("date_end", "<=", now),
            "&", ("state", "in", ["confirmed", "ongoing"]),
            "&", ("date_start", "<", end), ("date_end", ">", start),
        ])

    @api.model
    def _service_price(self, product, amount, company, currency, partner=False):
        """Interpret the rental grid as tax excluded and use the service's Odoo taxes."""
        taxes = product.sudo().taxes_id._filter_taxes_by_company(company)
        configured = bool(taxes)
        position = self.env["account.fiscal.position"].sudo().with_company(company)._get_fiscal_position(partner)
        if position:
            taxes = position.map_tax(taxes)
        totals = taxes.with_company(company).compute_all(
            amount, currency=currency, product=product, partner=partner or None, handle_price_include=False,
        )
        # Invoice lines expect the input price to already include only taxes configured as included.
        included = sum(item["amount"] for item in totals["taxes"] if item["price_include"])
        return {
            "tax_ids": taxes.ids, "taxes_configured": configured, "total": totals["total_included"],
            "invoice_unit": currency.round(amount + included),
        }

    def _require_role(self, group):
        if not (self.env.su or self.env.user.has_group("base.group_system")
                or self.env.user.has_group(group)):
            raise AccessError(_("Vous n'avez pas le rôle requis pour cette action."))

    def _check_bike_and_availability(self):
        self.ensure_one()
        if self.lot_id.bike_use != "rental" or self.lot_id.product_id.tracking != "serial":
            raise ValidationError(_("Choisissez un vélo destiné à la location et suivi en série."))
        if not self.warehouse_id or not self._stock_bikes(self.warehouse_id, self.lot_id):
            raise ValidationError(_("Le vélo doit être disponible dans le stock du magasin choisi."))
        blocked = self._blocked_bikes(self.lot_id, self.date_start, self.date_end, exclude_id=self.id)
        if blocked.filtered(lambda rental: rental.state in ("inspection", "maintenance")):
            raise ValidationError(_("Le vélo attend un contrôle ou un entretien."))
        if blocked:
            raise ValidationError(_("Ce vélo est déjà réservé ou en location sur cette période."))

    def write(self, vals):
        if self._system_fields() & vals.keys():
            raise ValidationError(_("Les valeurs calculées sont renseignées par les actions de la location."))
        protected = {"partner_id", "company_id", "warehouse_id", "lot_id", "date_start", "date_end", "channel"} & vals.keys()
        if protected and "state" in vals:
            raise ValidationError(_("Modifiez d'abord le brouillon, puis changez son statut."))
        if protected:
            self._require_role("velo_location.group_rental_seller")
            if any(rental.state != "draft" for rental in self):
                raise ValidationError(_("La réservation confirmée ne peut plus être modifiée."))
        note_roles = {
            "departure_note": ("confirmed", "velo_location.group_rental_seller"),
            "return_note": ("ongoing", "velo_location.group_rental_seller"),
            "inspection_note": ("inspection", "velo_location.group_rental_technician"),
            "damage_amount": ("inspection", "velo_location.group_rental_technician"),
            "damage_note": ("inspection", "velo_location.group_rental_technician"),
        }
        for field_name, (expected_state, group) in note_roles.items():
            if field_name in vals:
                self._require_role(group)
                if any(rental.state != expected_state for rental in self):
                    raise ValidationError(_("Ce constat ne peut pas être modifié dans ce statut."))
        if "damage_amount" in vals and vals["damage_amount"] < 0:
            raise ValidationError(_("Le montant des dégâts ne peut pas être négatif."))
        for field_name, allowed_states, stamp in [
            ("deposit_receipt_ref", ("confirmed",), "deposit_received_at"),
            ("deposit_return_ref", ("done", "cancelled"), "deposit_returned_at"),
        ]:
            if field_name in vals:
                self._require_role("velo_location.group_rental_seller")
                if any(record.state not in allowed_states or record[stamp] for record in self):
                    raise ValidationError(_("Cette référence de caution est déjà validée ou indisponible à cette étape."))

        if "state" not in vals:
            return super().write(vals)

        self.ensure_one()
        target = vals["state"]
        transitions = {
            ("draft", "confirmed"): "velo_location.group_rental_seller",
            ("draft", "cancelled"): "velo_location.group_rental_seller",
            ("confirmed", "ongoing"): "velo_location.group_rental_seller",
            ("confirmed", "cancelled"): "velo_location.group_rental_seller",
            ("ongoing", "inspection"): "velo_location.group_rental_seller",
            ("inspection", "done"): "velo_location.group_rental_technician",
            ("inspection", "maintenance"): "velo_location.group_rental_technician",
            ("maintenance", "inspection"): "velo_location.group_rental_technician",
        }
        group = transitions.get((self.state, target))
        if not group:
            raise ValidationError(_("Ce changement de statut n'est pas autorisé."))
        self._require_role(group)
        self.lot_id._lock_rental_stock()

        vals = dict(vals)
        if target == "confirmed":
            self._check_bike_and_availability()
            rate = self.env["velo.rental.rate"].sudo().search([("warehouse_id", "=", self.warehouse_id.id)])
            if not rate:
                raise ValidationError(_("Configurez les tarifs de location pour ce magasin."))
            days, price = rate._quote(self.date_start, self.date_end, self.lot_id.product_id)
            vals.update(billed_days=days, rental_price=price, deposit_amount=rate.deposit_amount,
                        rental_product_id=rate.rental_product_id.id, damage_product_id=rate.damage_product_id.id,
                        rate_currency_id=rate.currency_id.id)
        elif target == "ongoing":
            departure_time = fields.Datetime.now()
            if not self.date_start <= departure_time < self.date_end:
                raise ValidationError(_(
                    "Le départ doit avoir lieu pendant la période prévue. "
                    "Vérifiez les dates de la location."
                ))
            if not self.warehouse_id:
                # Existing reservations may predate the store field.
                warehouses = self.env["stock.warehouse"].sudo().search([("company_id", "=", self.company_id.id)])
                matching = warehouses.filtered(lambda warehouse: self._stock_bikes(warehouse, self.lot_id))
                if len(matching) != 1:
                    raise ValidationError(_("Impossible de déterminer le magasin de cette ancienne réservation."))
                super().write({"warehouse_id": matching.id})
            self._check_bike_and_availability()
            if self.sudo().search_count([
                ("id", "!=", self.id), ("lot_id", "=", self.lot_id.id), ("state", "=", "ongoing"),
            ], limit=1):
                raise ValidationError(_("Ce vélo est déjà sorti en location."))
            if self.deposit_amount and not self.deposit_received_at:
                raise ValidationError(_("Enregistrez la réception de la caution avant le départ."))
            if not (vals.get("departure_note", self.departure_note) or "").strip():
                raise ValidationError(_("Renseignez l'état du vélo au départ."))
            vals["actual_departure"] = departure_time
        elif target == "inspection" and self.state == "ongoing":
            if not (vals.get("return_note", self.return_note) or "").strip():
                raise ValidationError(_("Renseignez l'état du vélo au retour."))
            vals["actual_return"] = fields.Datetime.now()
            vals["inspection_note"] = False
        elif target == "inspection":
            vals["inspection_note"] = False
        elif target in ("done", "maintenance"):
            note = (vals.get("inspection_note", self.inspection_note) or "").strip()
            if not note:
                raise ValidationError(_("Renseignez la conclusion du contrôle."))
            if vals.get("damage_amount", self.damage_amount) and not (vals.get("damage_note", self.damage_note) or "").strip():
                raise ValidationError(_("Précisez le motif des dégâts avant de chiffrer leur facturation."))
            decision = _("Envoyé en entretien") if target == "maintenance" else _("Contrôle validé")
            timestamp = fields.Datetime.to_string(fields.Datetime.now())
            entry = "%s UTC — %s — %s\n%s" % (timestamp, self.env.user.name, decision, note)
            vals["inspection_history"] = "\n\n".join(filter(None, (self.inspection_history, entry)))
        return super().write(vals)

    def action_confirm(self):
        for rental in self:
            rental.write({"state": "confirmed"})

    def action_start(self):
        for rental in self:
            rental.write({"state": "ongoing"})

    def action_return(self):
        for rental in self:
            rental.write({"state": "inspection"})

    def action_approve_inspection(self):
        for rental in self:
            rental.write({"state": "done"})

    def action_request_maintenance(self):
        for rental in self:
            rental.write({"state": "maintenance"})

    def action_maintenance_done(self):
        for rental in self:
            rental.write({"state": "inspection"})

    def action_cancel(self):
        for rental in self:
            rental.write({"state": "cancelled"})

    def action_receive_deposit(self):
        self.ensure_one()
        self._require_role("velo_location.group_rental_seller")
        self.lot_id._lock_rental_stock()
        if self.state != "confirmed" or not self.deposit_amount or self.deposit_received_at:
            raise ValidationError(_("La caution ne peut pas être enregistrée dans ce statut."))
        if not (self.deposit_receipt_ref or "").strip():
            raise ValidationError(_("Indiquez la référence de réception de la caution."))
        super().write({"deposit_received_at": fields.Datetime.now()})

    def action_return_deposit(self):
        self.ensure_one()
        self._require_role("velo_location.group_rental_seller")
        self.lot_id._lock_rental_stock()
        if self.state not in ("done", "cancelled") or not self.deposit_received_at or self.deposit_returned_at:
            raise ValidationError(_("La caution ne peut pas être restituée dans ce statut."))
        if not (self.deposit_return_ref or "").strip():
            raise ValidationError(_("Indiquez la référence de restitution de la caution."))
        super().write({"deposit_returned_at": fields.Datetime.now()})

    def action_invoice(self):
        self.ensure_one()
        self._require_role("account.group_account_invoice")
        self.check_access("read")
        self.lot_id._lock_rental_stock()
        if self.state != "done" or not self.rental_product_id:
            raise ValidationError(_("Terminez une location tarifée avant de la facturer."))
        if not self.invoice_id:
            items = [(self.rental_product_id, self.rental_price, _("Location %s", self.name))]
            if self.damage_amount:
                items.append((self.damage_product_id, self.damage_amount, _("Dégâts : %s", self.damage_note)))
            lines = []
            for product, amount, description in items:
                price = self._service_price(product, amount, self.company_id, self.currency_id, self.partner_id)
                lines.append(fields.Command.create({
                    "product_id": product.id, "name": description, "quantity": 1,
                    "price_unit": price["invoice_unit"], "tax_ids": [fields.Command.set(price["tax_ids"])],
                }))
            invoice = self.env["account.move"].with_company(self.company_id).create({
                "move_type": "out_invoice", "partner_id": self.partner_id.id,
                "invoice_origin": self.name, "invoice_date": fields.Date.context_today(self), "invoice_line_ids": lines,
                "currency_id": self.currency_id.id,
            })
            # Accounting users can read the reservation and link the invoice through this action.
            super(VeloRental, self.sudo()).write({"invoice_id": invoice.id})
        return {
            "type": "ir.actions.act_window", "res_model": "account.move", "view_mode": "form",
            "res_id": self.invoice_id.id,
        }

from odoo import _, models


def _process_picking_validation_result(env, result):
    if not isinstance(result, dict):
        return result

    res_model = result.get("res_model")
    res_id = result.get("res_id")
    if not res_model or not res_id:
        return result

    wizard = env[res_model].browse(res_id).exists()
    if not wizard:
        return result

    if res_model == "stock.immediate.transfer":
        return wizard.process()

    if res_model == "stock.backorder.confirmation":
        return wizard.process()

    return result


def _finalize_picking(env, picking):
    picking.action_confirm()
    picking.action_assign()
    return _process_picking_validation_result(env, picking.button_validate())


class SaleOrder(models.Model):
    _inherit = "sale.order"

    def _get_auto_validation_outgoing_pickings(self):
        return self.picking_ids.filtered(
            lambda p: p.state not in ("done", "cancel") and p.picking_type_id.code == "outgoing"
        )

    def _get_insufficient_stock_moves(self, picking):
        source_location = picking.location_id
        if not source_location or source_location.usage != "internal":
            return [(_("No internal stock location is configured for %s.") % picking.display_name, None, None)]

        insufficient_moves = []
        required_by_product = {}
        for move in picking.move_ids.filtered(
            lambda m: m.state not in ("done", "cancel")
            and not m.scrapped
            and m.product_id
            and m.product_id.type == "product"
        ):
            required_by_product.setdefault(move.product_id, 0.0)
            required_by_product[move.product_id] += move.product_uom_qty

        for product, required_qty in required_by_product.items():
            available_qty = product.with_context(location=source_location.id).qty_available
            if available_qty < required_qty:
                insufficient_moves.append((product.display_name, available_qty, required_qty))

        return insufficient_moves

    def _log_auto_validation_note(self, message, picking=None):
        self.ensure_one()
        if picking:
            picking.message_post(body=message)
        self.message_post(body=message)

    def _auto_validate_delivery_pickings(self):
        for order in self:
            for picking in order._get_auto_validation_outgoing_pickings():
                insufficient_moves = order._get_insufficient_stock_moves(picking)
                if insufficient_moves:
                    if insufficient_moves[0][1] is None:
                        order._log_auto_validation_note(insufficient_moves[0][0], picking=picking)
                        continue

                    move_details = ", ".join(
                        _("%s: available %.2f / required %.2f") % (name, available, required)
                        for name, available, required in insufficient_moves
                    )
                    order._log_auto_validation_note(
                        _(
                            "Delivery %s was not auto-validated because the Stock location does not have enough quantity. %s"
                        )
                        % (picking.display_name, move_details),
                        picking=picking,
                    )
                    continue

                try:
                    _finalize_picking(order.env, picking)
                except Exception as exc:
                    order._log_auto_validation_note(
                        _("Delivery %s could not be auto-validated: %s") % (picking.display_name, str(exc)),
                        picking=picking,
                    )

    def action_confirm(self):
        result = super().action_confirm()
        self._auto_validate_delivery_pickings()
        return result


class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    def _get_auto_validation_incoming_pickings(self):
        return self.picking_ids.filtered(
            lambda p: p.state not in ("done", "cancel") and p.picking_type_id.code == "incoming"
        )

    def _log_receipt_auto_validation_note(self, message, picking=None):
        self.ensure_one()
        if picking:
            picking.message_post(body=message)
        self.message_post(body=message)

    def _auto_validate_receipt_pickings(self):
        for order in self:
            for picking in order._get_auto_validation_incoming_pickings():
                try:
                    _finalize_picking(order.env, picking)
                except Exception as exc:
                    order._log_receipt_auto_validation_note(
                        _("Receipt %s could not be auto-validated: %s") % (picking.display_name, str(exc)),
                        picking=picking,
                    )

    def button_confirm(self):
        result = super().button_confirm()
        self._auto_validate_receipt_pickings()
        return result

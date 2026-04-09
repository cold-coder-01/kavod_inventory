from odoo import models


class BookSaleWizard(models.TransientModel):
    _inherit = "book.sale.wizard"

    def action_confirm_sale(self):
        action = super().action_confirm_sale()

        sale_order_id = action.get("res_id") if isinstance(action, dict) else False
        if not sale_order_id or self.payment_method == "none":
            return action

        sale_order = self.env["sale.order"].browse(sale_order_id).exists()
        if sale_order:
            sale_order._auto_validate_delivery_pickings()

        return action

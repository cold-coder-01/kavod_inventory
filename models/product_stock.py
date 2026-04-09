from odoo import models, fields, api

class ProductTemplate(models.Model):
    _inherit = 'product.template'

    book_edition = fields.Char(string="Book Edition", help="e.g., 1st Edition, Revised")
    damage_count = fields.Float(string="Damaged Qty", default=0.0, readonly=True)
    is_damaged = fields.Boolean(string="Mark as Damaged", default=False)
    
    # Used for automated reordering logic later
    min_stock_level = fields.Float(string="Min Stock Level", default=5.0)

    def action_increment_damage(self):
        """
        Increments the damage count and ensures the 'is_damaged' 
        flag is set if the count is above zero.
        """
        for record in self:
            record.damage_count += 1
            if record.damage_count > 0:
                record.is_damaged = True
            
            # Professional UI feedback
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Inventory Update',
                    'message': f'Damage recorded for {record.name}. Total: {record.damage_count}',
                    'type': 'warning',
                    'sticky': False,
                }
            }
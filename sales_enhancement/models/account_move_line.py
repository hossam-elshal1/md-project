from odoo import models, fields

class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    margin_value = fields.Float(
        string='Margin',
        digits='Product Price',
        readonly=True,
        store=True
    )

    cost_value = fields.Float(
        string='Cost',
        digits='Product Price',
        readonly=True,
        store=True
    )


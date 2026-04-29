from odoo import models, fields
from odoo.tools import SQL

class AccountInvoiceReportExtended(models.Model):
    _inherit = 'account.invoice.report'
    _auto = False

    real_margin = fields.Float(
        string='Real Margin',
        readonly=True,
        group_operator='sum',
    )

    real_inventory_valuation = fields.Float(
        string='Real Inventory Valuation',
        readonly=True,
        group_operator='sum',
    )

    def _select(self):
        return SQL(
            "%s,"
            " line.margin_value AS real_margin,"
            " line.cost_value * line.quantity AS real_inventory_valuation",
            super()._select(),
        )

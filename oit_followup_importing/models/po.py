# -*- coding: utf-8 -*-

from odoo import _, api, fields, models
from odoo.exceptions import UserError


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    follow_import_id = fields.Many2one(comodel_name="followup.importing", string="Importing Reference", readonly=True)
    order_type = fields.Selection([('Local', 'Local'),
                                   ('Imported', 'Imported')], string="Order Type", required=True, )



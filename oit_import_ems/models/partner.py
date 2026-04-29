# -*- coding: utf-8 -*-

from odoo import _, api, fields, models
from odoo.exceptions import UserError
class ResCompany(models.Model):
    _inherit = 'res.company'
    import_card_num = fields.Char("Import Card Number")

class ResPartner(models.Model):
    _inherit = 'res.partner'

    is_import = fields.Boolean(string="Import Supplier",  )

    incoterm_id = fields.Many2one('account.incoterms', string='Default Incoterm',
                                  help='International Commercial Terms are a series of predefined commercial terms used in international transactions.')



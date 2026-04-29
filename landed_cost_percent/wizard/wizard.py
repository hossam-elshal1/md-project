# -*- coding: utf-8 -*-
# created by Ahmed Amen
##############################################################################

import datetime
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError, UserError
import json
from lxml import etree
from odoo import tools


class LandCostPercentWizard(models.TransientModel):
    _name = 'land_cost.percent.wizard'
    _description = 'Landed Cost Percent Wizard'

    stock_picking_ids = fields.Many2many(comodel_name="stock.picking",  string="Transfers", )
    wizard_line_ids = fields.Many2many(comodel_name="land_cost.move.line", )

    def get_move_lines(self):
        lines = []
        for picking in self.stock_picking_ids:
            for move in picking.move_ids_without_package:
                lines.append(
                    {
                        'move_id': move.id,
                    }
                )
        return lines

    def action_confirm(self):

        total_per=0.0
        for mov in self.wizard_line_ids:
            if mov.move_id:
                total_per += mov.percent
        if total_per !=100.0:
            raise UserError(_("The total Percent Not equal to 100 %!"))
        for move in self.wizard_line_ids:
            if move.move_id:
                move.move_id.land_cost_per = move.percent







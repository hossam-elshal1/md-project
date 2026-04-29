# -*- coding: utf-8 -*-
# created by Ahmed Amen
##############################################################################

import datetime
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError, UserError
import json
from lxml import etree
from odoo import tools


class ImportWizard(models.TransientModel):
    _name = 'import.followup.wizard'
    def get_default_lines(self):
        print("self._context, ",self._context)
        po = self.env['purchase.order'].browse(self._context['active_id'])

        lines = []
        for line in po.order_line:
            followup_qty = line.product_qty - line.followup_qty
            if followup_qty > 0.0:
                lines.append(
                    {
                        'product_id': line.product_id.id,
                        'product_qty': followup_qty,
                        'po_line_id': line.id,
                        'price_unit': line.price_unit,
                    }
                )
        wizard_lines = self.env['followup.product.line'].create(lines)

        return [(6, 0, wizard_lines.ids)]


    action_type = fields.Selection(string="Follow UP Action", selection=[('new', 'New Follow UP'), ('Current', 'Current Follow UP'), ],default="new", required=True, )
    track_type = fields.Selection(string="Tracking Type", selection=[('all', 'All in one'), ('Partially', 'Partially'), ],default="all", required=True, )
    po_id = fields.Many2one(comodel_name="purchase.order", string="Purchase", readonly=True, )
    followup_id = fields.Many2one(comodel_name="followup.importing", string="Follow UP", )
    wizard_line_ids = fields.Many2many(comodel_name="followup.product.line",default=get_default_lines  )

    def get_followup_lines(self):
        lines = []
        for line in self.po_id.order_line:
            followup_qty = line.product_qty - line.followup_qty
            if followup_qty > 0.0:
                lines.append(
                    {
                        'product_id': line.product_id.id,
                        'product_qty': followup_qty,
                        'po_line_id': line.id,
                        'price_unit': line.price_unit,
                    }
                )
        return lines

    # @api.onchange('track_type')
    # def onchange_method(self):
    #     if self.track_type == 'Partially':
    #         lines= self.get_followup_lines()
    #         wizard_lines = self.env['followup.product.line'].create(lines)
    #
    #         self.wizard_line_ids=[(6,0,wizard_lines.ids)]
    #     else:
    #         self.wizard_line_ids =False
    #



    @api.onchange('action_type')
    def onchange_action_type(self):
        filter = []
        if self.action_type == 'Current':
            follow = self.env['followup.importing'].search([("state","=",'doc'),("partner_id","=",self.po_id.partner_id.id),("incoterm_id","=",self.po_id.incoterm_id.id),("currency_id","=",self.po_id.currency_id.id)])
            filter=follow.ids
        return {'domain': {'followup_id': [('id', 'in', filter)]}}

    def action_confirm(self):
        if self.po_id:
            if self.action_type == 'Current':
                self.followup_id.purchase_ids = [(4,self.po_id.id)]
                self.po_id.follow_import_id =self.followup_id.id
                for line in self.wizard_line_ids:
                    line.po_line_id.followup_qty += line.product_qty
                    wizard_line = self.env['followup.product.line'].sudo().search([('po_line_id','=',line.po_line_id.id),('followup_id','=',self.followup_id.id)],limit=1)
                    if wizard_line:
                        wizard_line.product_qty +=line.product_qty
                    else:
                        line.followup_id = self.followup_id.id
            if self.action_type == 'new':
                follow = self.env['followup.importing'].create({
                    'partner_id':self.po_id.partner_id.id,
                    'incoterm_id':self.po_id.incoterm_id.id,
                    'purchase_ids':[(6,0,self.po_id.ids)],
                })
                self.po_id.follow_import_id = follow.id
                for line in self.wizard_line_ids:
                    line.followup_id =follow.id
                    line.po_line_id.followup_qty += line.product_qty




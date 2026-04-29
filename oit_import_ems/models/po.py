# -*- coding: utf-8 -*-

from odoo import _, api, fields, models
from odoo.exceptions import UserError


class PurchaseOrderLine(models.Model):
    _inherit = 'purchase.order.line'
    followup_id = fields.Many2one(comodel_name="followup.importing", string="Follow UP",copy=False )
    followup_qty = fields.Float(string="Followup Qty",copy=False,  required=False,readonly=True )

class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    follow_import_id = fields.Many2one(comodel_name="followup.importing", string="Importing Reference",copy=False, required=False, readonly=True)
    order_type = fields.Selection(string="Order Type", readonly=True, states={'draft': [('readonly', False)]},selection=[('Local', 'Local'), ('Imported', 'Imported'), ],defualt='Local', required=False, )
    followup_done = fields.Boolean(string="Followup Done",compute="_check_followup_done")
    len_followup = fields.Integer(string="Followup Importing", compute="_compute_len_followup_importing")

    def _check_followup_done(self):
        for rec in self:
            done= True
            for line in rec.order_line:
                if line.followup_qty != line.product_qty:
                    done=False
                    break
            rec.followup_done = done

    def followup_import(self):
        context = dict(self._context) or {}
        context['default_po_id'] = self.id
        context['default_action_type'] = 'new'
        return {
            'name':'Import Followup',
            'type':'ir.actions.act_window',
            'res_model':'import.followup.wizard',
            'view_type':'form',
            'view_mode':'form',
            'view_id':self.env.ref('oit_import_ems.import_followup_wizard_form').id,
            'context' : context,
            'target':'new',
        }

    @api.onchange('order_type')
    def onchange_order_type(self):
        if self.order_type and self.partner_id and self.order_type =='Imported':
            self.incoterm_id = self.partner_id.incoterm_id.id

    @api.depends('follow_import_id')
    def _compute_len_followup_importing(self):
        self.len_followup = len(self.mapped('follow_import_id'))

    def action_view_followup_importing(self):
        followup = self.mapped('follow_import_id')
        action = self.env['ir.actions.actions']._for_xml_id('oit_import_ems.action_followup_importing')
        if len(followup) > 1:
            action['domain'] = [('id', 'in', followup.ids)]
        elif len(followup) == 1:
            form_view = [(self.env.ref('oit_import_ems.followup_importing_form_view').id, 'form')]
            if 'views' in action:
                action['views'] = form_view + [(state, view) for state, view in action['views'] if view != 'form']
            else:
                action['views'] = form_view
            action['res_id'] = followup.id
        else:
            action = {'type': 'ir.actions.act_window_close'}
        return action
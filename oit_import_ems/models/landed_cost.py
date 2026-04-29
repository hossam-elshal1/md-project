# -*- coding: utf-8 -*-

from odoo import _, api, fields, models
from odoo.exceptions import UserError
import json


class LandedCost(models.Model):
    _inherit = 'stock.landed.cost'
    partner_id = fields.Many2one(comodel_name="res.partner", track_visibility='always',domain=[('is_import', '=', True)], string="Vendor",)
    followup_id = fields.Many2one(comodel_name="followup.importing",  string="Followup",)
    followup_domain = fields.Char(compute="_compute_followup_domain", readonly=True, store=False, )


    @api.depends("partner_id")
    def _compute_followup_domain(self):
        for rec in self:
            types = []
            if rec.partner_id:
                rec_ids = self.env['followup.importing'].sudo().search(
                    [('partner_id', '=', rec.partner_id.id), ('state', '=', 'done')])
                types = rec_ids.ids

            domain = ([("id", "in", types)])
            rec.followup_domain = json.dumps(domain)


    @api.onchange('followup_id')
    def onchange_followup_id(self):
        lst = []
        if self.followup_id:
            if self.followup_id:
                rec = self.followup_id
                # fees = rec.broker_fees + rec.window_fees + rec.customs_fees + rec.bank_exp_cost + rec.other_exp_amt + self.doc_cost
                if rec.broker_fees >0.0:
                    pro = self.env.ref('oit_import_ems.product_prod_broker_fees')
                    lst.append({
                       'product_id':pro.id,
                       'name':pro.name,
                       'account_id':pro.property_account_expense_id.id or pro.categ_id.property_account_expense_categ_id.id,
                       'split_method':pro.split_method or 'equal',
                       'price_unit':rec.broker_fees,
                    })
                if rec.customs_fees > 0.0:
                    pro = self.env.ref('oit_import_ems.product_prod_customs_fees')
                    lst.append({
                        'product_id': pro.id,
                        'name': pro.name,
                        'account_id': pro.property_account_expense_id.id or pro.categ_id.property_account_expense_categ_id.id,
                        'split_method': pro.split_method or 'equal',
                        'price_unit': rec.customs_fees,
                    })
                if rec.window_fees > 0.0:
                    pro = self.env.ref('oit_import_ems.product_prod_window_fees')
                    lst.append({
                        'product_id': pro.id,
                        'name': pro.name,
                        'account_id': pro.property_account_expense_id.id or pro.categ_id.property_account_expense_categ_id.id,
                        'split_method': pro.split_method or 'equal',
                        'price_unit': rec.window_fees,
                    })
                if rec.bank_exp_cost > 0.0:
                    pro = self.env.ref('oit_import_ems.product_prod_bank_exp_cost')
                    lst.append({
                        'product_id': pro.id,
                        'name': pro.name,
                        'account_id': pro.property_account_expense_id.id or pro.categ_id.property_account_expense_categ_id.id,
                        'split_method': pro.split_method or 'equal',
                        'price_unit': rec.bank_exp_cost,
                    })
                if rec.doc_cost > 0.0:
                    pro = self.env.ref('oit_import_ems.product_prod_doc_cost')
                    lst.append({
                        'product_id': pro.id,
                        'name': pro.name,
                        'account_id': pro.property_account_expense_id.id or pro.categ_id.property_account_expense_categ_id.id,
                        'split_method': pro.split_method or 'equal',
                        'price_unit': rec.doc_cost,
                    })
                if rec.other_exp_ids:
                    for line in rec.other_exp_ids:
                        pro = line.name
                        lst.append({
                            'product_id': pro.id,
                            'name': pro.name,
                            'account_id': pro.property_account_expense_id.id or pro.categ_id.property_account_expense_categ_id.id,
                            'split_method': pro.split_method or 'equal',
                            'price_unit': line.cost,
                        })


        print("lst ==> ",lst)
        self.cost_lines= False
        self.cost_lines = lst


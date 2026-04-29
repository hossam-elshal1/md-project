# -*- coding: utf-8 -*-

from odoo import _, api, fields, models, exceptions
from odoo.exceptions import UserError, ValidationError


class FollowupLandedLines(models.Model):
    _name = 'followup.laned.lines'
    _description = 'Followup Landed Lines'

    followup_id = fields.Many2one('followup.importing')
    type = fields.Selection([('broker_customs', 'Broker & Customs'),
                             ('doc_credit', 'Documentary Credits'),
                             ('model_4', 'Model 4'),
                             ('model_11', 'Model 11'),
                             ('other', 'Other Expenses')],string="Type", required=True)

    account_id = fields.Many2one('account.account', String="Account")
    product_id = fields.Many2one('product.product')
    amount = fields.Float(string="Amount", compute="_compute_amount_landed")

    @api.depends('followup_id', 'type')
    def _compute_amount_landed(self):
        for rec in self:
            if rec.type == 'broker_customs':
                rec.amount = rec.followup_id.total_broker_customer
            elif rec.type == 'doc_credit':
                rec.amount = rec.followup_id.doc_cost
            elif rec.type == 'model_4':
                rec.amount = rec.followup_id.bank_exp_cost
            elif rec.type == 'model_11':
                rec.amount = rec.followup_id.total_currency
            elif rec.type == 'other':
                rec.amount = rec.followup_id.other_exp_amt
            else:
                rec.amount = 0.0



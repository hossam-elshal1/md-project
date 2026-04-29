# -*- coding: utf-8 -*-

from odoo import _, api, fields, models
from odoo.exceptions import UserError
class SheppingTrackState(models.Model):
    _name = 'shepping.track.state'
    _rec_name = 'name'
    _order = 'rec_index desc'


    name = fields.Char()
    rec_index = fields.Integer(string="Index", required=False, )
    incoterm_ids = fields.Many2many('account.incoterms', string='incoterms')



class ResPartner(models.Model):
    _inherit = 'account.incoterms'


    stage_ids = fields.Many2many('shepping.track.state', string='Shepping Tracking')



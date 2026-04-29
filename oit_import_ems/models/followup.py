# -*- coding: utf-8 -*-

from odoo import _, api, fields, models, exceptions
from odoo.exceptions import UserError, ValidationError


class FollowupImporting(models.Model):
    _name = 'followup.importing'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'
    _description = 'Followup Importing'

    def get_default_info(self):
        rec_ids = self.env['imp.model4'].sudo().search([('is_default', '=', True)])
        return [(6, 0, rec_ids.ids)]

    def _get_default_stage_id(self):
        if self.incoterm_id and self.incoterm_id.stage_ids:
            return self.incoterm_id.stage_ids[-1].id
        else:
            return False


    name = fields.Char(readonly=True)
    partner_id = fields.Many2one(comodel_name="res.partner", track_visibility='always',
                                 domain=[('is_import', '=', True)], string="Vendor", required=True, readonly=True,states={'doc': [('readonly', False)]} )
    date = fields.Date(string="Date", track_visibility='always', readonly=True, default=fields.Date.context_today,states={'doc': [('readonly', False)]} )
    exp_date = fields.Date(string="Expected Date", required=False, readonly=True, states={'doc': [('readonly', False)]})
    state = fields.Selection(string="Status",
                             selection=[('doc', 'Documents Process'),('track', 'Shipping Track'), ('send_broker', 'Broker And Customs'),
                                        ('credit', 'Documentary Credits'),
                                        ('model4', 'Model 4'), ('model11', 'Model 11'),('win', 'Al Nafiza'),
                                        ('done', 'Done'), ('cancel', 'Cancelled'), ], default='doc', tracking=True,required=False, )

    purchase_ids = fields.Many2many(comodel_name="purchase.order", string="Purchase Orders", required=False,
                                    readonly=True, )
    purchase_line_ids = fields.One2many(comodel_name="followup.product.line", readonly=True, inverse_name="followup_id",
                                        string="Purchase Lines", required=False, )
    company_id = fields.Many2one('res.company', readonly=True, default=lambda self: self.env.user.company_id.id)
    total_cost = fields.Float(string="Total Cost",compute="compute_total_cost", store=True)
    total_amount = fields.Float(string="Total Amount", required=False, compute="compute_total_amount", store=True)
    total_landed_cost = fields.Float(string="Landed Cost", compute="_compute_total_landed_cost")

    is_back = fields.Boolean(string="", )
    packing_list = fields.Boolean(string="Packing list", readonly=True, states={'doc': [('readonly', False)]}, )
    attach_packing = fields.Binary(string="Packing List Attachment", readonly=True,
                                   states={'doc': [('readonly', False)]}, )
    file_name = fields.Char('File Name Attach Packing', readonly=True, )

    conformity = fields.Boolean(string="Certificate of Conformity", readonly=True,
                                states={'doc': [('readonly', False)]}, )
    attach_conformity = fields.Binary(string="Conformity Attachment", readonly=True,
                                      states={'doc': [('readonly', False)]}, )
    f_name_conformity = fields.Char('File Name Attach Packing', readonly=True, )

    # ref_num = fields.Char(string="Reference No", readonly=True, required=False, )
    # container_num = fields.Integer(string="Container No", readonly=True, required=False, )
    # inv_date = fields.Date(string="Invoice Date", readonly=True, tracking=True, required=False, )
    currency_id = fields.Many2one('res.currency', readonly=True, string='Currency',
                                  help="Currency as per company's country.",
                                  default=lambda self: self.env.user.company_id.currency_id, required=False)
    # product_ids = fields.One2many(comodel_name="import.product", inverse_name="import_id", string="Products", readonly=True, required=False, )
    attach_inv_details = fields.Binary(string="Invoice Details Attachment", readonly=True,
                                       states={'doc': [('readonly', False)]}, )
    fname_attach_inv_details = fields.Char('File Name Invoice Details', readonly=True,
                                           states={'doc': [('readonly', False)]}, )
    # material = fields.Char(string="Materials", required=False, readonly=True, )
    # cost = fields.Float(string="Total Cost", required=False, readonly=True, )

    # Documents Process
    # request_no = fields.Char(string="Request No", required=False, readonly=True,states={'doc': [('readonly', False)]}, )
    # reference_no = fields.Char(string="Reference No", required=False, readonly=True,states={'doc': [('readonly', False)]})
    bl_no = fields.Char(string="BL No", required=False,  states={'doc': [('readonly', False)]})
    shipping_company_id = fields.Many2one(comodel_name="shipping.company", string="Shipping Company", required=False,
                                           states={'doc': [('readonly', False)]})
    shipping_type_id = fields.Many2one(comodel_name="shipping.type", string="Shipping Type", required=False,
                                        states={'doc': [('readonly', False)]})
    shipping_city_id = fields.Many2one(comodel_name="shipping.city", string="To City", required=False, 
                                       states={'doc': [('readonly', False)]})
    shipping_port_id = fields.Many2one(comodel_name="shipping.port", string="TO Port", required=False, 
                                       states={'doc': [('readonly', False)]})
    origin_cert = fields.Boolean(string="Origin Certificate",  states={'doc': [('readonly', False)]})
    attach_certificate = fields.Binary(string="Attach Certificate", 
                                       states={'doc': [('readonly', False)]})
    file_name_cert = fields.Char('File Name',  states={'doc': [('readonly', False)]})
    attach_shipment_cer = fields.Binary(string="Shipment Certificate", 
                                        states={'doc': [('readonly', False)]})
    fname_shipment_cer = fields.Char('Shipment File Name', states={'doc': [('readonly', False)]})

    incoterm_id = fields.Many2one('account.incoterms', string='Default Incoterm', states={'track': [('readonly', False)]})
    tage_id = fields.Many2one('shepping.track.state', string='Stage', ondelete='restrict', track_visibility='onchange',
                              index=True,default=_get_default_stage_id,domain="[('incoterm_ids', '=', incoterm_id)]", copy=False)


    # Sending to Broker
    broker_id = fields.Many2one(comodel_name="res.broker", string="Broker Name")
    sent_date = fields.Date(string="Sent Date")
    customs_no = fields.Char(string="Customs No")
    customs_fees = fields.Float(string="Customs Fees")
    broker_fees = fields.Float(string="Broker Fees")

    attach_origin_country = fields.Binary(string="Origin Country")  # hidden
    fname_origin_country = fields.Char('Origin Country File Name')  # hidden
    total_broker_customer = fields.Float(string="Total Broker & Customs", compute="_compute_total_broker_customer")

    # Clearance and Customs
    # sadad_state = fields.Selection(string="Sadad Status", selection=[('paid', 'Paid'), ('not_paid', 'Not Paid'), ],
    #                                 states={'clear': [('readonly', False)]}, required=False, )
    # attach_fees = fields.Binary(string="Attach Fees",  states={'clear': [('readonly', False)]}, )
    # file_name_fees = fields.Char('File Name',  states={'clear': [('readonly', False)]}, )

    # Documentary Credits
    doc_order_date = fields.Date(string="Order Date")
    doc_close_date = fields.Date(string="Close Date")
    doc_cost = fields.Float(string="Amount")
    source_bank_id = fields.Many2one('res.bank', string='Source Bank')
    send_bank_id = fields.Many2one('res.bank', string='Send Bank')

    # Model4
    bank_id = fields.Many2one('res.bank', string='Send Bank')
    model_number = fields.Char(string='Model Number')
    model_date = fields.Date(string='Model Date')
    company_address = fields.Char("Address",compute="compute_address")
    import_card_num = fields.Char("Import Card Number",related="company_id.import_card_num")
    item_id = fields.Many2one(comodel_name="imp.item", string="Item",)
    qty_id = fields.Many2one(comodel_name="imp.qty", string="Quantity")
    contract_id = fields.Many2one(comodel_name="imp.item", string="Contract")
    origin_country = fields.Many2one(comodel_name="imp.country", string="country of origin ",)
    country_id = fields.Many2one('res.country', string='Country Goods Import',
                                 help='Restrict the applicability of code to a country.')
    finance_source = fields.Many2one(comodel_name="imp.finance", string="Finance Source")
    finance_pay = fields.Many2one(comodel_name="imp.payterm", string="Payment Term")
    bank_exp_cost = fields.Float(string="Bank Expenses",)
    receipt_num = fields.Char(string="Receipt number ")
    receipt_date = fields.Char(string="Receipt Date ")
    other_info_ids = fields.One2many(comodel_name="imp.model4", inverse_name="followup_id", string="Other Info",
                                      default=get_default_info)

    # model11
    model_bank_num = fields.Char(string="Model Bank Number")
    policy_num = fields.Char(string="Policy Number")
    model_date_open = fields.Date(string="Model Open Date")
    model_amount = fields.Float(string="Amount")
    model11_bank = fields.Many2one('res.bank', string='Model Date')
    model11_vendor = fields.Many2one('res.partner', string='For Vendor')
    shipping_num = fields.Char(string="Shipping Number")
    shipping_date = fields.Date(string="Shipping Date")
    shipping_currency_id = fields.Many2one('res.currency', string='Shipping Currency')
    rate = fields.Float(string="Rate")
    inv_seq = fields.Char(string="Invoice Sequence")
    inv_num = fields.Char(string="Invoice Number")
    total_currency = fields.Float(string="Total Currency", compute="_compute_total_currency")

    # windows
    window_fees = fields.Float(string="Fees")
    win_date = fields.Date(string="Date")
    fname_win_attach = fields.Char('Window File Name')
    win_attach = fields.Binary(string="Attachments")

    #other
    other_exp_ids = fields.One2many(comodel_name="imp.other_exp", inverse_name="follow_id", string="Other Expenses")
    other_exp_amt = fields.Float(string="Other Expenses Amount", compute="compute_other_exp_amt",store=True)

    # landed followup
    followup_landed_lines_ids = fields.One2many('followup.laned.lines', 'followup_id', string="Landed Lines")
    len_landed_cost = fields.Integer(compute="_compute_len_landed_cost", string="Landed Cost")
    len_purchase = fields.Integer(compute="_compute_len_purchase", string="Purchase Order")

    @api.depends('broker_fees','customs_fees')
    def _compute_total_broker_customer(self):
        for rec in self:
            rec.total_broker_customer = rec.broker_fees + rec.customs_fees

    @api.depends('model_amount', 'rate')
    def _compute_total_currency(self):
        for rec in self:
            rec.total_currency = rec.model_amount * rec.rate

    @api.onchange('incoterm_id')
    def _get_stage_id(self):
        if self.incoterm_id and self.incoterm_id.stage_ids:
            self.tage_id = self.incoterm_id.stage_ids[-1].id
        else:
            self.tage_id = False

    @api.depends('other_exp_ids')
    def compute_other_exp_amt(self):
       for rec in self:
           total =0.0
           for line in rec.other_exp_ids:
               total += line.cost
           rec.other_exp_amt = total

    @api.depends('company_id')
    def compute_address(self):
        if self.company_id:
            self.company_address = self.company_id.street or '' + ' ' + self.company_id.city or ''+ ' ' + self.company_id.country_id.name or ''

        pass

    @api.depends('total_broker_customer', 'doc_cost', 'bank_exp_cost', 'total_currency', 'other_exp_amt')
    def _compute_total_landed_cost(self):
        for rec in self:
            rec.total_landed_cost = rec.total_broker_customer + self.doc_cost + rec.bank_exp_cost + rec.total_currency + rec.other_exp_amt

    @api.depends('total_landed_cost', 'total_amount')
    def compute_total_cost(self):
        for rec in self:
            fees = rec.total_landed_cost + rec.total_amount
            rec.total_cost = fees

    # @api.onchange('incoterm_id')
    # def onchange_incoterm_id(self):
    #     if self.incoterm_id:
    #         self.shipping_stage_id = [(6, 0, self.incoterm_id.stage_ids.ids)]

    @api.depends('purchase_line_ids','purchase_line_ids.price_subtotal', 'purchase_ids')
    def compute_total_amount(self):
        for rec in self:
            total = 0.0
            for line in rec.purchase_line_ids:
                total += line.price_subtotal
            rec.total_amount = total

    def action_create_rfq(self):
        po = self.env['purchase.order'].create({
            'follow_import_id': self.id,
            'partner_id': self.partner_id.id,
            'order_type': 'Imported',
        })
        self.purchase_id = po.id
        if self.attach_packing:
            self.env['ir.attachment'].create({
                'name': self.file_name,
                'datas': self.attach_packing,
                'type': 'binary',
                'res_model': po._name,
                'res_id': po.id,
                'res_name': po.name,
            })
        pass

    def action_send_broker(self):
        if self.broker_id.mail:
            if '@' not in self.broker_id.mail:
                raise UserError(_("Invalid E-mail of broker!!"))
        else:
            raise UserError(_("Please select broker First!!"))

        mail_template = self.env.ref('oit_import_ems.email_broker_template')
        mail_template.send_mail(self.id, force_send=True)
        pass

    @api.model_create_multi
    def create(self, vals_list):
        orders = self.browse()
        for vals in vals_list:
            company_id = vals.get('company_id', self.default_get(['company_id'])['company_id'])
            # Ensures default picking type and currency are taken from the right company.
            self_comp = self.with_company(company_id)
            vals['name'] = self_comp.env['ir.sequence'].next_by_code('follow.imp') or '/'
            orders |= super(FollowupImporting, self_comp).create(vals)
            display_msg = ''
            if orders.partner_id:
                display_msg += "Vendor : " + orders.partner_id.name + """<br/>"""
            if display_msg != '':
                orders.message_post(body=display_msg)
        return orders

    def action_cancel(self):
        self.state = 'cancel'

    def action_back(self):
        if self.state == 'done':
            self.state = 'win'
            self.is_back = True
        elif self.state == 'win':
            self.state = 'model11'
            self.is_back = True
        elif self.state == 'model11':
            self.state = 'model4'
            self.is_back = True
        elif self.state == 'model4':
            self.state = 'credit'
            self.is_back = True
        elif self.state == 'credit':
            self.state = 'send_broker'
            self.is_back = True
        elif self.state == 'send_broker':
            self.state = 'track'
            self.is_back = True
        elif self.state == 'track':
            self.state = 'doc'
            self.is_back = True

    def action_done(self):
        if self.state == 'doc':
            self.state = 'track'
            self.is_back = False
        elif self.state == 'track':
            self.state = 'send_broker'
            self.is_back = False
        elif self.state == 'send_broker':
            self.state = 'credit'
            self.is_back = False
        elif self.state == 'credit':
            self.state = 'model4'
            self.is_back = False
        elif self.state == 'model4':
            self.state = 'model11'
            self.is_back = False
        elif self.state == 'model11':
            self.state = 'win'
            self.is_back = False
        elif self.state == 'win':
            self.state = 'done'
            self.is_back = False


    def unlink(self):
        if any(rec.state == 'done' for rec in self):
            raise exceptions.ValidationError(_('Cannot delete  records After Done !'))
        return super(FollowupImporting, self).unlink()

    def action_create_landed_cost(self):
        for rec in self:
            purchase = self.purchase_ids[0]
            if not rec.followup_landed_lines_ids:
                raise UserError(_("Please add landed cost lines first"))
            else:
                landed_cost = self.env['stock.landed.cost'].create({
                    'partner_id': rec.partner_id.id,
                    'followup_id': rec.id,
                    'picking_ids': [(6, 0, purchase.mapped('picking_ids').ids)],
                    'cost_lines': [(0, 0, {
                        'product_id': line.product_id.id,
                        'account_id': line.account_id.id,
                        'name': line.product_id.name,
                        'split_method': 'equal',
                        'price_unit': line.amount,
                    }) for line in rec.followup_landed_lines_ids],
                })

    @api.depends('purchase_ids')
    def _compute_len_purchase(self):
        self.len_purchase = len(self.mapped('purchase_ids'))

    def action_view_purchase_orders(self):
        purchase = self.mapped('purchase_ids')
        action = self.env['ir.actions.actions']._for_xml_id('purchase.purchase_rfq')
        if len(purchase) > 1:
            action['domain'] = [('id', 'in', purchase.ids)]
        elif len(purchase) == 1:
            form_view = [(self.env.ref('purchase.purchase_order_form').id, 'form')]
            if 'views' in action:
                action['views'] = form_view + [(state, view) for state, view in action['views'] if view != 'form']
            else:
                action['views'] = form_view
            action['res_id'] = purchase.id
        else:
            action = {'type': 'ir.actions.act_window_close'}
        return action

    def _compute_len_landed_cost(self):
        self.len_landed_cost = len(self.env['stock.landed.cost'].search([('followup_id', '=', self.id)]))

    def action_view_landed_cost(self):
        landed = self.env['stock.landed.cost'].search([('followup_id', '=', self.id)])
        action = self.env['ir.actions.actions']._for_xml_id('stock_landed_costs.action_stock_landed_cost')
        if len(landed) > 1:
            action['domain'] = [('id', 'in', landed.ids)]
        elif len(landed) == 1:
            form_view = [(self.env.ref('stock_landed_costs.view_stock_landed_cost_form').id, 'form')]
            if 'views' in action:
                action['views'] = form_view + [(state, view) for state, view in action['views'] if view != 'form']
            else:
                action['views'] = form_view
            action['res_id'] = landed.id
        else:
            action = {'type': 'ir.actions.act_window_close'}
        return action
# -*- coding: utf-8 -*-

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError, AccessError
import base64
import re

import logging

_logger = logging.getLogger(__name__)


class FollowupImporting(models.Model):
    _name = 'followup.importing'
    _description = 'Followup Importing'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _check_company_auto = True
    _rec_name = 'name'
    _order = "id desc"

    # action
    purchase_id = fields.Many2one(comodel_name="purchase.order", string="Purchase Order", readonly=True)
    company_id = fields.Many2one('res.company', readonly=True, default=lambda self: self.env.company)
    name = fields.Char(readonly=True)
    partner_id = fields.Many2one(comodel_name="res.partner", track_visibility='always', string="Vendor", required=True,
                                 readonly=True)
    date = fields.Date(string="Date", track_visibility='always', readonly=True, default=fields.Date.context_today)
    branch_id = fields.Many2one(comodel_name="res.branch", track_visibility='always', string="Branch", readonly=True,
                                required=True)

    is_back = fields.Boolean(string="Is Back")
    packing_list = fields.Boolean(string="Packing list", readonly=True)
    attach_packing = fields.Binary(string="Packing List Attachment", readonly=True)
    file_name = fields.Char('File Name Attach Packing', readonly=True)
    ref_num = fields.Char(string="Reference No", readonly=True, required=False)
    container_num = fields.Integer(string="Container No", readonly=True, required=False)
    inv_date = fields.Date(string="Invoice Date", readonly=True, tracking=True, required=False)
    currency_id = fields.Many2one('res.currency', readonly=True, string='Currency',
                                  help="Currency as per company's country.",
                                  default=lambda self: self.env.user.company_id.currency_id, required=False)
    country_id = fields.Many2one('res.country', readonly=True, string='Country')
    invoice_to = fields.Many2one('invoice.person', readonly=True, string='Invoice To')
    orgn_country_id = fields.Many2one('origin.country', readonly=True, string='Origin Country')
    material_type = fields.Many2one('material.type', readonly=True, string='Materials Type')
    # product_ids = fields.One2many(comodel_name="import.product", inverse_name="import_id", string="Products", readonly=True)
    attach_inv_details = fields.Binary(string="Invoice Details Attachment", readonly=True)
    fname_attach_inv_details = fields.Char('File Name Invoice Details', readonly=True)
    material = fields.Char(string="Materials", readonly=True)
    cost = fields.Float(string="Cost", readonly=True)

    # Documents Process
    request_no = fields.Char(string="Request No", readonly=True)
    reference_no = fields.Char(string="Reference No", readonly=True)
    bl_no = fields.Char(string="BL No", readonly=True)
    shipping_company_id = fields.Many2one(comodel_name="shipping.company", string="Shipping Company", readonly=True)
    shipping_type_id = fields.Many2one(comodel_name="shipping.type", string="Shipping Type", 
                                       readonly=True)
    shipping_city_id = fields.Many2one(comodel_name="shipping.city", string="To City", readonly=True)
    shipping_port_id = fields.Many2one(comodel_name="shipping.port", string="TO Port", readonly=True)
    exp_date = fields.Date(string="Expected Date", readonly=True)
    origin_cert = fields.Boolean(string="Origin Certificate", readonly=True)
    attach_certificate = fields.Binary(string="Attach Certificate", readonly=True)
    file_name_cert = fields.Char('File Name', readonly=True)
    attach_shipment_cer = fields.Binary(string="Shipment Certificate", readonly=True, attachment=True)
    fname_shipment_cer = fields.Char('Shipment File Name', readonly=True)
    attach_saber_cer = fields.Binary(string="Saber Certificate", readonly=True)
    fname_saber_cer = fields.Char('Saber File Name', readonly=True)
    # Sending to Broker
    send_broker = fields.Boolean(string="Sent to Broker", readonly=True)
    broker_id = fields.Many2one(comodel_name="res.broker", string="Broker Name", readonly=True, required=False)
    sent_date = fields.Date(string="Sent Date", readonly=True)
    attach_origin_country = fields.Binary(string="Origin Country", readonly=True)
    fname_origin_country = fields.Char('Origin Country File Name', readonly=True)  # hidden
    contact_to = fields.Many2one(comodel_name="send.contact", string="Contact To", readonly=True)
    deliver_to = fields.Many2one(comodel_name="send.deliver", string="Deliver To", readonly=True)
    contact_phone = fields.Char(string="Contact Phone", readonly=True)
    site_url = fields.Char(string="Stored Location", readonly=True)

    # Clearance and Customs
    sadad_state = fields.Selection([('paid', 'Paid'),
                                    ('not_paid', 'Not Paid')], string="Sadad Status", readonly=True)
    broker_fees = fields.Float(string="Broker Fees", readonly=True)
    attach_fees = fields.Binary(string="Attach Fees", readonly=True)
    file_name_fees = fields.Char('File Name', readonly=True)
    customs_no = fields.Char(string="Customs No", readonly=True)
    customs_fees = fields.Float(string="Customs Fees", readonly=True)
    sadad_ref = fields.Char(string="Sadad Ref", readonly=True)
    attachment_ids = fields.Many2many(comodel_name="ir.attachment", readonly=1, string="Attachments", attachment=True)

    state = fields.Selection([('inv', 'Invoice Details'),
                              ('doc', 'Documents Process'),
                              ('send_broker', 'Send to Broker.'),
                              ('clear', 'Clearance and Customs'),
                              ('send_action', 'Send Internal Actions '),
                              ('done', 'Done'), ('cancel', 'Cancelled')], string="Status", default='inv', tracking=True,
                             required=False)

    def get_all_attachment(self):
        for res in self:
            binry_filde = {
                'attach_packing': res.file_name,
                'attach_shipment_cer': res.fname_shipment_cer,
                'attach_inv_details': res.fname_attach_inv_details,
                'attach_saber_cer': res.fname_saber_cer,
                'attach_fees': res.file_name_fees,
                'attach_certificate': res.file_name_cert,
                'attach_origin_country': res.fname_origin_country,
            }
            attachment_ids = []
            for rec in binry_filde:
                data = getattr(res, rec)
                if data:
                    attach_id = self.env['ir.attachment'].sudo().search(
                        [('name', '=', binry_filde[rec]), ('res_id', '=', res.id),
                         ('res_model', '=', 'followup.importing')])
                    if not attach_id:
                        attach_data = {
                            'name': binry_filde[rec],
                            'res_name': res.name,
                            'datas': data,
                            'type': 'binary',
                            'res_model': 'followup.importing',
                            'res_id': res.id,
                        }
                        attach_id = self.env['ir.attachment'].create(attach_data)
                    attachment_ids.append(attach_id.id)
            return attachment_ids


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
        _logger.info("********* Email Temp ***************")
        _logger.info('Can not import xlsxwriter`.')
        mail_template = self.env.ref('oit_followup_importing.import_email_broker_template', raise_if_not_found=False)
        _logger.info("mail_template  ", mail_template)
        attach_ids = self.get_all_attachment()
        self.attachment_ids = [(6, 0, attach_ids)]
        mail_template.attachment_ids = [(6, 0, attach_ids)]

        ctx = {
            'default_model': self._name,
            'default_res_id': self.ids[0],
            'default_use_template': bool(mail_template),
            'default_template_id': mail_template.id,
            'default_composition_mode': 'comment',
            'custom_layout': "mail.mail_notification_light",
            'proforma': self.env.context.get('proforma', False),
            'force_email': True,
            'model_description': self.name,
        }
        return {
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'mail.compose.message',
            'views': [(False, 'form')],
            'view_id': False,
            'target': 'new',
            'context': ctx,
        }

    @api.model
    def create(self, values):
        values['name'] = self.env['ir.sequence'].next_by_code('follow.imp')
        new_rec = super(FollowupImporting, self).create(values)
        display_msg = ''
        if new_rec.partner_id:
            display_msg += "Vendor : " + new_rec.partner_id.name + """ - """
        if new_rec.inv_date:
            display_msg += "Date : " + str(new_rec.inv_date) + """ - """
        if new_rec.branch_id:
            display_msg += "Branch : " + new_rec.branch_id.name

        if display_msg != '':
            new_rec.message_post(body=display_msg)

        return new_rec

    def action_cancel(self):
        self.state = 'cancel'

    def action_back(self):
        if self.state == 'done':
            self.state = 'send_action'
            self.is_back = True
        elif self.state == 'send_action':
            self.state = 'clear'
            self.is_back = True
        elif self.state == 'clear':
            self.state = 'send_broker'
            self.is_back = True
        elif self.state == 'send_broker':
            self.state = 'doc'
            self.is_back = True
        elif self.state == 'doc':
            self.state = 'inv'
            self.is_back = True

    def action_done(self):
        if self.state == 'inv':
            self.state = 'doc'
            self.is_back = False
        elif self.state == 'doc':
            self.state = 'send_broker'
            self.is_back = False
        elif self.state == 'send_broker':
            self.state = 'clear'
            self.is_back = False
        elif self.state == 'clear':
            self.state = 'send_action'
            self.is_back = False
        elif self.state == 'send_action':
            self.state = 'done'
            self.is_back = False

    def unlink(self):
        if any(rec.state == 'done' for rec in self):
            raise ValidationError(_('Cannot delete  records After Done !'))
        return super(FollowupImporting, self).unlink()


class ResBranch(models.Model):
    _name = 'res.branch'
    _rec_name = 'name'
    _description = 'Followup Importing'
    name = fields.Char(string="Branch Name", required=True, )


class ShippingCompany(models.Model):
    _name = 'shipping.company'
    _rec_name = 'name'
    _description = 'Shipping Company'
    name = fields.Char(string="Company Name", required=True, )


class ShippingType(models.Model):
    _name = 'shipping.type'
    _rec_name = 'name'
    _description = 'Shipping Type'
    name = fields.Char(string="Type Name", required=True, )


class ShippingCity(models.Model):
    _name = 'shipping.city'
    _rec_name = 'name'
    _description = 'Shipping To city'
    name = fields.Char(string="City Name", required=True, )


class ShippingPort(models.Model):
    _name = 'shipping.port'
    _rec_name = 'name'
    _description = 'Shipping To Port'
    name = fields.Char(string="Port name", required=True, )


class ResBroker(models.Model):
    _name = 'res.broker'
    _rec_name = 'name'
    _description = 'Broker'
    name = fields.Char(string="Broker name", required=True, )
    mail = fields.Char(string="Broker E-mail",  )


class InvoicePerson(models.Model):
    _name = 'invoice.person'
    _rec_name = 'name'
    _description = 'New Description'

    name = fields.Char()


class OriginCountry(models.Model):
    _name = 'origin.country'
    _rec_name = 'name'
    _description = 'New Description'

    name = fields.Char()


class MaterialType(models.Model):
    _name = 'material.type'
    _rec_name = 'name'
    _description = 'New Description'

    name = fields.Char()


class SendDeliver(models.Model):
    _name = 'send.deliver'
    _rec_name = 'name'
    _description = 'New Description'

    name = fields.Char()


class SendContact(models.Model):
    _name = 'send.contact'
    _rec_name = 'name'
    _description = 'New Description'

    name = fields.Char()
# class import_product(models.Model):
#     _name = 'import.product'
#     _rec_name = 'name'
#     _description = 'Followup Importing'
#     name = fields.Char(string="Materials", required=True, )
#     cost = fields.Float(string="Cost",  required=True, )
#     import_id = fields.Many2one(comodel_name="followup.importing", string="import DOC",  )

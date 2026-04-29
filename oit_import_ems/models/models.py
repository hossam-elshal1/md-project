# -*- coding: utf-8 -*-

from odoo import _, api, fields, models, exceptions
from odoo.exceptions import UserError, ValidationError


class FollowupProductLine(models.Model):
    _name = 'followup.product.line'
    _rec_name = 'product_id'

    product_id = fields.Many2one(comodel_name="product.product", string="Product", required=False, )
    po_line_id = fields.Many2one(comodel_name="purchase.order.line", string="PO Line", required=False, )
    order_id = fields.Many2one(comodel_name="purchase.order",related="po_line_id.order_id",store=True,readonly=True, string="Order Reference", required=False, )
    product_qty = fields.Float(string="Quantity",  required=False, )
    price_unit = fields.Float(string="Price Unit",  required=False, )
    price_subtotal = fields.Float(string="Subtotal",  required=False,compute="compute_subtotal",store=True )
    followup_id = fields.Many2one(comodel_name="followup.importing", string="Follow UP",copy=False )

    @api.onchange('po_line_id','product_qty')
    def onchange_method(self):
        available = self.po_line_id.product_qty - self.po_line_id.followup_qty
        if self.product_qty >available:
            raise ValidationError(_('The Available Quantity Tracking is : %s  Can Not set Quantity More than it !.')%str(available))


    @api.depends('product_qty','price_unit','product_id')
    def compute_subtotal(self):
        for rec in self:
            rec.price_subtotal = rec.product_qty * rec.price_unit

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
    mail = fields.Char(string="Broker E-mail", required=False, )


class ImpItem(models.Model):
    _name = 'imp.item'
    _rec_name = 'name'
    name = fields.Char(string="name", required=True, )


class ImpQty(models.Model):
    _name = 'imp.qty'
    _rec_name = 'name'
    name = fields.Char(string="name", required=True, )


class ImpContract(models.Model):
    _name = 'imp.contract'
    _rec_name = 'name'
    name = fields.Char(string="name", required=True, )


class ImpCountry(models.Model):
    _name = 'imp.country'
    _rec_name = 'name'
    name = fields.Char(string="name", required=True, )


class ImpFinance(models.Model):
    _name = 'imp.finance'
    _rec_name = 'name'
    name = fields.Char(string="name", required=True, )


class ImpPayterm(models.Model):
    _name = 'imp.payterm'
    _rec_name = 'name'
    name = fields.Char(string="name", required=True, )



class ImpModel4Name(models.Model):
    _name = 'imp.model4.name'
    _rec_name = 'name'
    name = fields.Char(string="name", required=True, )


class ImpModel4(models.Model):
    _name = 'imp.model4'
    _rec_name = 'ref_id'
    ref_id = fields.Many2one(comodel_name="imp.model4.name", string="Name", required=True, )
    is_default = fields.Boolean(string="Set As Default",  )
    followup_id = fields.Many2one(comodel_name="followup.importing", string="Followup", required=False, )

class ImpOtherExp(models.Model):
    _name = 'imp.other_exp'
    _rec_name = 'name'
    name = fields.Many2one(comodel_name="product.product",domain=[('type','=','service'),('landed_cost_ok','=',True)], required=True, )
    cost = fields.Float(string="Cost",  required=False, )
    follow_id = fields.Many2one(comodel_name="followup.importing", string="Followup", required=False, )


# -*- coding: utf-8 -*-

from odoo import _, api, fields, models,tools
from odoo.exceptions import UserError
from odoo.addons.landed_cost_percent.models import prod_land_cost
from odoo.addons import decimal_precision as dp



class AdjustmentLines(models.Model):
    _inherit = 'stock.valuation.adjustment.lines'
    land_cost_per = fields.Float(string="Percent",readonly=True, required=False, )
class StockMove(models.Model):
    _inherit = 'stock.move'
    land_cost_per = fields.Float(string="Land Cost Percent", readonly=True, required=False, )
    cost_id = fields.Many2one(comodel_name="stock.landed.cost.lines", string="", required=False, )

class LandCostMoveLine(models.Model):
    _name = 'land_cost.move.line'
    _rec_name = 'move_id'

    product_id = fields.Many2one(comodel_name="product.product",related="move_id.product_id", store =True, string="Product", required=False, )
    move_id = fields.Many2one(comodel_name="stock.move",readonly=True, string="Product Move", store =True,required=False, )
    cost_id = fields.Many2one(comodel_name="stock.landed.cost.lines",readonly=True, string="Line Cost", store =True,required=False, )
    picking_id = fields.Many2one(comodel_name="stock.picking",related="move_id.picking_id", store =True, string="Picking", required=False, )
    percent = fields.Float(string="Percent(%)",  required=False,store =True, )
    qty = fields.Float(string="Qty",related="move_id.quantity",  required=False,store =True, )

    @api.onchange('percent')
    def onchange_percent(self):
        if self.percent>100.0:
            raise UserError(_("The Percent of product Move : %s Can not be more than 100 !") % self.product_id.name)
        if self.percent<0.0:
            raise UserError(_("The Percent of product Move : %s Can not be less than 0.0 !") % self.product_id.name)
        if self.percent and not self.move_id:
            raise UserError(_("Not allowed To add New Lines !!"))


class LandedCost(models.Model):
    _inherit = 'stock.landed.cost.lines'

    split_method = fields.Selection(prod_land_cost.SPLIT_METHOD, string='Split Method', required=True)
    move_ids = fields.One2many(comodel_name="stock.move", inverse_name="cost_id", string="moves", required=False, )

    @api.onchange('cost_id','product_id')
    def onchange_product_cost(self):
        print("cost ==> ",self.cost_id)
        moves = self.mapped('cost_id.picking_ids').mapped('move_ids_without_package')
        print("moves ==> ", moves)
        self.move_ids = [(6,0,moves.ids)]


    def get_move_lines(self):
        lines = []
        for picking in self.cost_id.picking_ids:
            for move in picking.move_ids_without_package:
                line_ids = self.env['land_cost.move.line'].sudo().search([('move_id','=',move.id),('cost_id','=',self.id),('percent','>',0.0)])
                if line_ids:
                    lines += line_ids.ids
                else:
                    line_id = self.env['land_cost.move.line'].sudo().create({'move_id':move.id,'cost_id':self.id})
                    lines.append(line_id.id)
        return lines

    def set_percent(self):
        print("followup_import")
        context = dict(self._context) or {}
        context['default_stock_picking_ids'] = [(6,0,self.cost_id.picking_ids.ids)]
        lines = self.get_move_lines()
        context['default_wizard_line_ids'] = [(6,0,lines)]
        print("context ==> ",context)
        return {
            'name':'Landed Cost Product Move',
            'type':'ir.actions.act_window',
            'res_model':'land_cost.percent.wizard',
            'view_type':'form',
            'view_mode':'form',
            'view_id':self.env.ref('landed_cost_percent.landed_cost_percent_wizard_form').id,
            'context' : context,
            'target':'new',
        }


class StockLandedCost(models.Model):
    _inherit = 'stock.landed.cost'

    def get_valuation_lines(self):
        lines = []
        for move in self.mapped('picking_ids').mapped('move_ids_without_package'):
            # it doesn't make sense to make a landed cost for a product that isn't set as being valuated in real time at real cost
            if move.product_id.valuation != 'real_time' or move.product_id.cost_method != 'fifo':
                continue
            vals = {
                'product_id': move.product_id.id,
                'move_id': move.id,
                'quantity': move.product_qty,
                'land_cost_per': move.land_cost_per,
                'former_cost': move.value,
                'weight': move.product_id.weight * move.product_qty,
                'volume': move.product_id.volume * move.product_qty
            }
            lines.append(vals)

        if not lines and self.mapped('picking_ids'):
            raise UserError(
                _("You cannot apply landed costs on the chosen transfer(s). Landed costs can only be applied for products with automated inventory valuation and FIFO costing method."))
        return lines

    def compute_landed_cost(self):
        AdjustementLines = self.env['stock.valuation.adjustment.lines']
        AdjustementLines.search([('cost_id', 'in', self.ids)]).unlink()

        digits = dp.get_precision('Product Price')(self._cr)
        towrite_dict = {}
        for cost in self.filtered(lambda cost: cost.picking_ids):
            print("cost ==> ",cost)
            total_qty = 0.0
            total_cost = 0.0
            total_weight = 0.0
            total_volume = 0.0
            total_line = 0.0
            all_val_line_values = cost.get_valuation_lines()
            for val_line_values in all_val_line_values:
                for cost_line in cost.cost_lines:
                    percent_line = self.env['land_cost.move.line'].sudo().search(
                        [('move_id', '=', val_line_values['move_id']), ('cost_id', '=', cost_line.id), ('percent', '>', 0.0)])
                    percent = percent_line.percent or 0.0

                    val_line_values.update({'cost_id': cost.id, 'cost_line_id': cost_line.id,'land_cost_per':percent})
                    self.env['stock.valuation.adjustment.lines'].create(val_line_values)
                total_qty += val_line_values.get('quantity', 0.0)
                total_weight += val_line_values.get('weight', 0.0)
                total_volume += val_line_values.get('volume', 0.0)

                former_cost = val_line_values.get('former_cost', 0.0)
                # round this because former_cost on the valuation lines is also rounded
                total_cost += tools.float_round(former_cost, precision_digits=digits[1]) if digits else former_cost

                total_line += 1

            for line in cost.cost_lines:
                value_split = 0.0
                for valuation in cost.valuation_adjustment_lines:
                    value = 0.0
                    if valuation.cost_line_id and valuation.cost_line_id.id == line.id:
                        if line.split_method == 'by_quantity' and total_qty:
                            per_unit = (line.price_unit / total_qty)
                            value = valuation.quantity * per_unit
                        elif line.split_method == 'by_percent':
                            value = line.price_unit *(valuation.land_cost_per/100.0)
                        elif line.split_method == 'by_weight' and total_weight:
                            per_unit = (line.price_unit / total_weight)
                            value = valuation.weight * per_unit
                        elif line.split_method == 'by_volume' and total_volume:
                            per_unit = (line.price_unit / total_volume)
                            value = valuation.volume * per_unit
                        elif line.split_method == 'equal':
                            value = (line.price_unit / total_line)
                        elif line.split_method == 'by_current_cost_price' and total_cost:
                            per_unit = (line.price_unit / total_cost)
                            value = valuation.former_cost * per_unit
                        else:
                            value = (line.price_unit / total_line)

                        if digits:
                            value = tools.float_round(value, precision_digits=digits[1], rounding_method='UP')
                            fnc = min if line.price_unit > 0 else max
                            value = fnc(value, line.price_unit - value_split)
                            value_split += value

                        if valuation.id not in towrite_dict:
                            towrite_dict[valuation.id] = value
                        else:
                            towrite_dict[valuation.id] += value
        for key, value in towrite_dict.items():
            AdjustementLines.browse(key).write({'additional_landed_cost': value})
        return True

# coding: utf-8
##############################################################################
{
    'name': 'Sales Enhancement',
    'version': '1.0',
    'author': 'OIT SOLUTIONS',
    'website': 'https://oit-solution.com',
    "license": "LGPL-3",
    'category': 'Sale',
    'depends': ['base', 'sale', 'sales_team', 'account',],
    'data': ['views/sale_order.xml','views/account_invoice_report_view.xml',],

    'installable': True,
    'application': True,
    'auto_install': False,
}

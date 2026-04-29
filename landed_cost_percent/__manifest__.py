# coding: utf-8
##############################################################################
{
    'name': 'Landed Cost By Percent',
    'version': '1.0',
    'author': 'OIT SOLUTIONS',
    'website': 'https://oit-solution.com',
    "license": "LGPL-3",
    'category': 'Stock',
    'depends': ['base',
                'stock',
                'purchase_stock',
                'stock_landed_costs',
                'account',
                ],
    'data': [

        'security/ir.model.access.csv',
        'views/landed_cost.xml',
        'wizard/wizard.xml',

    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}

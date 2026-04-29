# coding: utf-8
{
    'name': 'Follow-up Importing',

    'version': '1.0',

    'author': 'OIT SOLUTIONS',

    'website': 'https://oit-solution.com',

    "license": "LGPL-3",

    'category': 'Stock',

    'depends': ['base',
                'purchase',
                'purchase_stock',
                'stock_landed_costs',
                'account',
                ],

    'data': [
        # security
        'security/groups.xml',
        'security/ir.model.access.csv',
        # views
        'views/followup.xml',
        'views/po.xml',
        'views/landed_cost.xml',
        'views/temp.xml',
        'views/incoterm.xml',
        'views/partner.xml',
        # wizard
        'wizard/wizard.xml',
    ],

    'installable': True,
    'application': True,
}

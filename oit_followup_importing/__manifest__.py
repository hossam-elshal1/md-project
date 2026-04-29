# coding: utf-8
{
    'name': 'Follow-up Importing',

    'summary': """
        Follow-up Importing
    """,

    'description': """
        Follow-up Importing
    """,

    'version': '1.0',

    'author': 'Tarek Alhawy/OIT SOLUTIONS',

    'website': 'https://oit-solution.com',

    "license": "LGPL-3",

    'category': 'Stock',

    'depends': ['base', 'purchase'],

    'data': [
        # data
        'data/sequence.xml',
        # security
        'security/groups.xml',
        'security/ir.model.access.csv',
        # views
        'views/followup.xml',
        'views/po.xml',
        'views/temp.xml',
    ],

    'installable': True,
    'application': True,
    'auto_install': False,

    'price': 0.0,
    'currency': 'EUR',

    'images': ['static/description/banner.png'],

    'sequence': 50,
}

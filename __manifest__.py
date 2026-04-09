{
    'name': 'Kavod Bookstore: Inventory',
    'version': '1.0',
    'summary': 'Edition tracking, Damage management, and Reordering logic',
    'category': 'Kavod Spiritual Books/Inventory',
    'author': 'Abel Melese',
    'depends': ['stock', 'purchase', 'website_sale', 'bookstore_kavod', 'kavod_purchase', 'kavod_sale'],
    'data': [
        'security/ir.model.access.csv',
        'views/inventory_menu_views.xml',
        'views/website_sale_templates.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            'kavod_inventory/static/src/scss/shop_grid.scss',
        ],
    },
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}

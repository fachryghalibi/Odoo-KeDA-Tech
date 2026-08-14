{
    'name': 'Material Management',
    'version': '14.0.1.0.0',
    'summary': 'Material registration and management',
    'description': 'Backend test module for material management.',
    'category': 'Operations',
    'author': 'Fachruddin Ghalibi',
    'depends': [
        'base',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/menu_views.xml',
        'views/material_views.xml',
        'views/supplier_views.xml',
    ],
    'installable': True,
    'application': True,
}

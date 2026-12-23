# Created by Emity
{'name': 'Paste Transfer Lines',
 'summary': 'Add product demand to an open inventory transfer.',
 'description': '\n'
                '        Adds a button "Paste Lines" to Stock Pickings to easily import '
                'lines \n'
                '        by pasting tabular data (Code, Description, Barcode, Quantity).\n'
                '    ',
 'author': 'Emity',
 'website': 'https://emity.gr',
 'category': 'Inventory',
 'version': '17.0.1.0.3',
 'depends': ['stock'],
 'data': ['security/ir.model.access.csv',
          'wizard/import_stock_lines_wizard_views.xml',
          'views/stock_picking_views.xml'],
 'license': 'OPL-1',
 'installable': True,
 'maintainer': 'Emity',
 'support': 'info@emity.gr',
 'images': ['static/description/banner.png']}

# Created by Emity
{'name': 'Paste Purchase Lines',
 'summary': 'Add supplier order lines to draft or sent requests for quotation.',
 'description': '\n'
                '        Adds a button "Paste Lines" to Purchase Orders to easily import '
                'lines \n'
                '        by pasting tabular data (Code, Description, Barcode, Quantity).\n'
                '    ',
 'author': 'Emity',
 'website': 'https://emity.gr',
 'category': 'Purchase',
 'version': '16.0.1.0.3',
 'depends': ['purchase'],
 'data': ['security/ir.model.access.csv',
          'wizard/import_purchase_lines_wizard_views.xml',
          'views/purchase_order_views.xml'],
 'license': 'OPL-1',
 'installable': True,
 'maintainer': 'Emity',
 'support': 'info@emity.gr',
 'images': ['static/description/banner.png']}

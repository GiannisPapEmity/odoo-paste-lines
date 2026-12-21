# Created by Emity
{'name': 'Paste Invoice Lines',
 'summary': 'Add items to draft customer invoices and vendor bills.',
 'description': '\n'
                '        Adds a button "Paste Lines" to Invoices/Bills to easily import '
                'lines \n'
                '        by pasting tabular data (Code, Description, Barcode, Quantity).\n'
                '    ',
 'author': 'Emity',
 'website': 'https://emity.gr',
 'category': 'Accounting',
 'version': '16.0.1.0.1',
 'depends': ['account'],
 'data': ['security/ir.model.access.csv',
          'wizard/import_account_lines_wizard_views.xml',
          'views/account_move_views.xml'],
 'license': 'OPL-1',
 'installable': True,
 'maintainer': 'Emity',
 'support': 'info@emity.gr',
 'images': ['static/description/banner.png']}

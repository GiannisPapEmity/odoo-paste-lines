from odoo.tests import tagged
from odoo.addons.account.tests.common import AccountTestInvoicingCommon


@tagged('post_install', '-at_install')
class TestPaste(AccountTestInvoicingCommon):
    def test_paste(self):
        partner = self.env['res.partner'].create({'name': 'Sample shop'})
        product = self.env['product.product'].create({
            'name': 'Sample product', 'default_code': 'EM-01', 'barcode': 'EM-BAR',
            'list_price': 22, 'standard_price': 11,
        })
        
        doc = self.env['account.move'].create({'move_type': 'out_invoice', 'partner_id': partner.id})
        wizard = self.env['import.account.lines.wizard'].create({
            'move_id': doc.id,
            'input_text': '\t\tEM-BAR\t2\nEM-01\tTest\t\t1,5\nBAD\tMissing\t\t2\nEM-01\tTest\t\tNaN\nEM-01\tTest\t\t0',
            'greek_format': True,
        })
        wizard.action_apply()
        rows = doc.invoice_line_ids
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows.product_id, product)
        self.assertEqual(sorted(rows.mapped('quantity')), [1.5, 2.0])

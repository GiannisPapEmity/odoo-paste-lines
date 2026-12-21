from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestPaste(TransactionCase):
    def test_paste(self):
        partner = self.env['res.partner'].create({'name': 'Sample shop'})
        product = self.env['product.product'].create({
            'name': 'Sample product', 'default_code': 'EM-01', 'barcode': 'EM-BAR',
            'list_price': 22, 'standard_price': 11,
        })
        pt = self.env['stock.picking.type'].search([('code', '=', 'outgoing')], limit=1)
        doc = self.env['stock.picking'].create({'picking_type_id': pt.id, 'location_id': pt.default_location_src_id.id, 'location_dest_id': self.env.ref('stock.stock_location_customers').id})
        wizard = self.env['import.stock.lines.wizard'].create({
            'picking_id': doc.id,
            'input_text': '\t\tEM-BAR\t2\nEM-01\tTest\t\t1,5\nBAD\tMissing\t\t2\nEM-01\tTest\t\tNaN\nEM-01\tTest\t\t0',
            'greek_format': True,
        })
        wizard.action_apply()
        rows = doc.move_ids
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows.product_id, product)
        self.assertEqual(sorted(rows.mapped('product_uom_qty')), [1.5, 2.0])

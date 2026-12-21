# -*- coding: utf-8 -*-
from odoo import api, models

class SaleOrder(models.Model):
    _inherit = "sale.order"

    def action_open_import_sale_lines_wizard(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Paste Lines",
            "res_model": "import.sale.lines.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_order_id": self.id},
        }

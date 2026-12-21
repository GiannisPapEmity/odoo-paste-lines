# -*- coding: utf-8 -*-
from odoo import api, models

class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    def action_open_import_purchase_lines_wizard(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Paste Lines",
            "res_model": "import.purchase.lines.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_order_id": self.id},
        }

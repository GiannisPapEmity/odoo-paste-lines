# -*- coding: utf-8 -*-
from odoo import api, models

class StockPicking(models.Model):
    _inherit = "stock.picking"

    def action_open_import_stock_lines_wizard(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Paste Lines",
            "res_model": "import.stock.lines.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_picking_id": self.id},
        }

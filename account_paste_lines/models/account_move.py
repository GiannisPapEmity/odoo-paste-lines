# -*- coding: utf-8 -*-
from odoo import api, models

class AccountMove(models.Model):
    _inherit = "account.move"

    def action_open_import_account_lines_wizard(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Paste Lines",
            "res_model": "import.account.lines.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_move_id": self.id},
        }

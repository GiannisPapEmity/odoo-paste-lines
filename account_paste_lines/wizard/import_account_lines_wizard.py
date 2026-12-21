# -*- coding: utf-8 -*-
import math
from markupsafe import Markup
import csv
import io
import logging

from odoo import api, fields, models, _
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)


class ImportAccountLinesWizard(models.TransientModel):
    _name = "import.account.lines.wizard"
    _description = "Paste TSV to create account move lines"

    move_id = fields.Many2one(
        "account.move",
        string="Invoice/Bill",
        required=True,
        readonly=True,
        default=lambda self: self.env.context.get("default_move_id") or self.env.context.get("active_id"),
    )
    input_text = fields.Text(
        string="Paste lines (TSV)",
        required=True,
        help=("One line per product. Columns separated by TABs:\n"
              "default_code<TAB>description<TAB>barcode<TAB>quantity"),
    )
    greek_format = fields.Boolean(
        string="Ελληνική μορφή αριθμών",
        default=True,
        help="Αν ενεργοποιηθεί, η τελεία (.) αντιμετωπίζεται ως χιλιάδες και το κόμμα (,) ως δεκαδικά.",
    )

    # -----------------------------
    # Helpers
    # -----------------------------
    def _parse_float(self, value, default=0.0):
        """Parse a number, optionally handling Greek format (dot=thousands, comma=decimal)."""
        if value is None:
            return default
        text = str(value).strip().replace(" ", "")
        if not text:
            return default
        if self.greek_format:
            if "," in text and "." in text:
                if text.rfind(",") > text.rfind("."):
                    text = text.replace(".", "").replace(",", ".")
                else:
                    text = text.replace(",", "")
            elif "," in text:
                parts = text.split(",")
                if len(parts) > 1 and len(parts[-1]) == 3 and "".join(parts).isdigit():
                    text = "".join(parts)
                else:
                    text = text.replace(",", ".")
            elif "." in text:
                parts = text.split(".")
                if len(parts) > 1 and len(parts[-1]) == 3 and "".join(parts).isdigit():
                    text = "".join(parts)
        else:
            text = text.replace(",", ".")
        try:
            return float(text)
        except Exception:
            return default

    def _find_product(self, col1, col2, col3):
        Product = self.env["product.product"]

        barcode = (col3 or "").strip()
        if barcode:
            prod = Product.search([("barcode", "=", barcode)], limit=1)
            if prod:
                return prod

        code = (col1 or "").strip() or (col2 or "").strip()
        if code:
            prod = Product.search([("default_code", "=", code)], limit=1)
            if prod:
                return prod

        return False

    def _get_account(self, move, product):
        # Determine account based on move type (sale vs purchase)
        if move.is_sale_document(include_receipts=True):
            return product.property_account_income_id or product.categ_id.property_account_income_categ_id
        elif move.is_purchase_document(include_receipts=True):
            return product.property_account_expense_id or product.categ_id.property_account_expense_categ_id
        return False

    def _prepare_line_vals(self, move, product, qty):
        name = product.display_name
        
        account = self._get_account(move, product)

        # tax_ids intentionally omitted: it is a stored precomputed field on
        # account.move.line (_compute_tax_ids), which picks taxes_id /
        # supplier_taxes_id per document type, filtered per company hierarchy
        # + fiscal position, with fallback to the account's default taxes —
        # same as adding the line in the UI.
        vals = {
            "move_id": move.id,
            "product_id": product.id,
            "name": name,
            "product_uom_id": product.uom_id.id,
            "quantity": qty,
            "price_unit": product.lst_price if move.is_sale_document(include_receipts=True) else product.standard_price,
        }
        if account:
            vals["account_id"] = account.id
        return vals

    # -----------------------------
    # Actions
    # -----------------------------
    def action_apply(self):
        self.ensure_one()
        move = self.move_id
        if not move:
            raise UserError(_("No move in context."))

        move.check_access_rights('write')

        move.check_access_rule('write')
        if move.state != 'draft' or not move.is_invoice(include_receipts=True):
            raise UserError(_('This document cannot accept pasted lines.'))
        self = self.with_company(move.company_id)
        move = move.with_env(self.env)
        text = (self.input_text or "").strip("\r\n")
        if not text:
            raise UserError(_("Please paste at least one line."))

        f = io.StringIO(text)
        reader = csv.reader(f, delimiter="\t")

        created_count = 0
        skipped_lines = []
        not_found = []

        for idx, row in enumerate(reader, start=1):
            if not row or (len(row) == 1 and not (row[0] or "").strip()):
                continue

            while len(row) < 4:
                row.append("")
            col1, col2, col3, col4 = [c.strip() if isinstance(c, str) else c for c in row[:4]]

            qty = self._parse_float(col4, default=0.0)
            if not math.isfinite(qty) or qty <= 0.0:
                skipped_lines.append((idx, "Non-positive quantity"))
                continue

            product = self._find_product(col1, col2, col3)
            if not product:
                not_found.append((idx, col1, col2, col3))
                continue

            try:
                with self.env.cr.savepoint():
                    vals = self._prepare_line_vals(move, product, qty)
                    self.env["account.move.line"].create(vals)
                created_count += 1
            except Exception as e:
                _logger.exception("Failed creating AML (line %s): %s", idx, e)
                skipped_lines.append((idx, "Could not create line"))

        lines = [_("Created lines: %s") % created_count]
        if not_found:
            lines.append(_("Products not found (line, col1, col2, col3):"))
            for item in not_found[:50]:
                lines.append(" - %s: %s | %s | %s" % item)
        if skipped_lines:
            lines.append(_("Skipped lines (line, reason):"))
            for item in skipped_lines[:50]:
                lines.append(" - %s: %s" % item)

        msg = "\n".join(lines)
        move.message_post(body=Markup("<pre>%s</pre>") % msg)

        return {"type": "ir.actions.client", "tag": "reload"}

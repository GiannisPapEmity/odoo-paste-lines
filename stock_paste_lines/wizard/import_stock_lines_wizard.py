# -*- coding: utf-8 -*-
import math
from markupsafe import Markup
import csv
import io
import logging

from odoo import api, fields, models, _
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)


class ImportStockLinesWizard(models.TransientModel):
    _name = "import.stock.lines.wizard"
    _description = "Paste TSV to create stock moves"

    picking_id = fields.Many2one(
        "stock.picking",
        string="Picking",
        required=True,
        readonly=True,
        default=lambda self: self.env.context.get("default_picking_id") or self.env.context.get("active_id"),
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

    def _prepare_line_vals(self, picking, product, qty):
        return {
            "picking_id": picking.id,
            "name": product.display_name,
            "product_id": product.id,
            "product_uom": product.uom_id.id,
            "product_uom_qty": qty,
            "location_id": picking.location_id.id,
            "location_dest_id": picking.location_dest_id.id,
            "picking_type_id": picking.picking_type_id.id,
        }

    # -----------------------------
    # Actions
    # -----------------------------
    def action_apply(self):
        self.ensure_one()
        picking = self.picking_id
        if not picking:
            raise UserError(_("No picking in context."))

        picking.check_access_rights('write')

        picking.check_access_rule('write')
        if picking.state in ('cancel', 'done'):
            raise UserError(_('This document cannot accept pasted lines.'))
        self = self.with_company(picking.company_id)
        picking = picking.with_env(self.env)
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
                    vals = self._prepare_line_vals(picking, product, qty)
                    self.env["stock.move"].create(vals)
                created_count += 1
            except Exception as e:
                _logger.exception("Failed creating Stock Move (line %s): %s", idx, e)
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
        picking.message_post(body=Markup("<pre>%s</pre>") % msg)

        return {"type": "ir.actions.client", "tag": "reload"}

# -*- coding: utf-8 -*-
import math
from markupsafe import Markup
import csv
import io
import logging

from odoo import api, fields, models, _
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)


class ImportSaleLinesWizard(models.TransientModel):
    _name = "import.sale.lines.wizard"
    _description = "Paste TSV to create sale order lines"

    order_id = fields.Many2one(
        "sale.order",
        string="Order",
        required=True,
        readonly=True,
        default=lambda self: self.env.context.get("default_order_id") or self.env.context.get("active_id"),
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
        """Match product per rules: barcode (col3) -> default_code (col1) -> col2 as default_code."""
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

    def _compute_price_unit(self, order, product, qty):
        """Compute price using order's pricelist when available; fallback to list price."""
        pricelist = order.pricelist_id
        partner = order.partner_id
        price = product.lst_price

        # Try standard pricelist API if available
        if pricelist and hasattr(pricelist, "get_product_price"):
            try:
                price = pricelist.get_product_price(product, qty, partner) or price
            except Exception as e:
                _logger.debug("Pricelist.get_product_price failed: %s", e)

        # Some deployments provide _get_product_price or price_get
        elif pricelist and hasattr(pricelist, "_get_product_price"):
            try:
                price = pricelist._get_product_price(product, qty, uom=product.uom_id, date=order.date_order)
            except Exception as e:
                _logger.debug("Pricelist._get_product_price failed: %s", e)
        elif pricelist and hasattr(pricelist, "price_get"):
            try:
                res = pricelist.price_get(product.id, qty, partner.id)
                if isinstance(res, dict):
                    price = res.get(pricelist.id, price)
            except Exception as e:
                _logger.debug("Pricelist.price_get failed: %s", e)

        return float(price or 0.0)

    def _prepare_line_vals(self, order, product, qty):
        name = product.get_product_multiline_description_sale() or product.display_name
        price_unit = self._compute_price_unit(order, product, qty)
        # tax_ids intentionally omitted: it is a stored precomputed field on
        # sale.order.line (_compute_tax_ids), which applies the product taxes
        # filtered per company hierarchy + fiscal position, same as the UI.
        return {
            "order_id": order.id,
            "product_id": product.id,
            "name": name,
            "product_uom": product.uom_id.id,
            "product_uom_qty": qty,
            "price_unit": price_unit,
        }

    # -----------------------------
    # Actions
    # -----------------------------
    def action_apply(self):
        self.ensure_one()
        order = self.order_id
        if not order:
            raise UserError(_("No order in context."))

        order.check_access_rights('write')

        order.check_access_rule('write')
        if order.state != 'draft':
            raise UserError(_('This document cannot accept pasted lines.'))
        self = self.with_company(order.company_id)
        order = order.with_env(self.env)
        text = (self.input_text or "").strip("\r\n")
        if not text:
            raise UserError(_("Please paste at least one line."))

        f = io.StringIO(text)
        reader = csv.reader(f, delimiter="\t")

        created_count = 0
        skipped_lines = []
        not_found = []

        for idx, row in enumerate(reader, start=1):
            # Skip blank/whitespace-only lines
            if not row or (len(row) == 1 and not (row[0] or "").strip()):
                continue

            # Normalize to 4 columns (pad missing)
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
                    vals = self._prepare_line_vals(order, product, qty)
                    self.env["sale.order.line"].create(vals)
                created_count += 1
            except Exception as e:
                _logger.exception("Failed creating SOL (line %s): %s", idx, e)
                skipped_lines.append((idx, "Could not create line"))

        # Build feedback message and post to chatter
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
        order.message_post(body=Markup("<pre>%s</pre>") % msg)

        # Close the wizard and refresh the order view
        return {"type": "ir.actions.client", "tag": "reload"}

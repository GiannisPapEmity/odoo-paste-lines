# Paste Sales Lines

![Paste Sales Lines](static/description/banner.png)

Add products to a draft quotation from spreadsheet rows.

**Created by [Emity](https://emity.gr/)** · Odoo 18 · LGPL-3

## Installation

Add the parent folder to the Odoo addons path. Restart Odoo, update the Apps list and search for sale_paste_lines. Remove the Apps filter to see technical modules. Install with sale available.

## Workflow

1. Open a draft quotation and select Paste Lines.
2. Copy four tab-separated columns without a header. Keep blank cells in place. The wizard checks the barcode first, then the internal reference. If that reference is blank it can use column two as a reference.
3. Apply once and check the document chatter for created or skipped lines. Review the quotation prices and taxes before sending it.

Rows are appended. Repeating a paste creates more lines. Use unique references and positive quantities in the product unit. In Greek number mode a single separator followed by three digits can indicate thousands. Use ungrouped numbers and check the result.

[Example TSV](example.tsv) — reference, description, barcode, quantity. Use Greek number mode for the decimal comma.

## Support and licensing

info@emity.gr · [License](LICENSE) · [Copyright](COPYRIGHT)

Created and maintained by Emity. Copyright 2026 Emity for its contributions. Original author credit — Ioannis Papadopoulos / Emity.

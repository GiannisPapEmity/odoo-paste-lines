# Paste Transfer Lines

![Paste Transfer Lines](static/description/banner.png)

Add product demand to an open inventory transfer.

**Created by [Emity](https://emity.gr/)** · Odoo 16 · OPL-1

## Installation

Add the parent folder to the Odoo addons path. Restart Odoo, update the Apps list and search for stock_paste_lines. Remove the Apps filter to see technical modules. Install with stock available.

## Workflow

1. Open a transfer that is neither done nor cancelled and select Paste Lines.
2. Copy four tab-separated columns without a header. Keep blank cells in place. The wizard checks the barcode first, then the internal reference. If that reference is blank it can use column two as a reference.
3. Apply once and check the document chatter for created or skipped lines. Check locations and quantities before reserving or validating the transfer.

Rows are appended. Repeating a paste creates more lines. Use unique references and positive quantities in the product unit. In Greek number mode a single separator followed by three digits can indicate thousands. Use ungrouped numbers and check the result.

[Example TSV](example.tsv) — reference, description, barcode, quantity. Use Greek number mode for the decimal comma.

## Support and licensing

info@emity.gr · [License](LICENSE) · [Copyright](COPYRIGHT)

Created and maintained by Emity. Copyright 2026 Emity for its contributions. Original author credit — Ioannis Papadopoulos / Emity. Upon official release by Emity, recipients obtaining this module directly from Emity through its official distribution channels have written permission to use and modify it for their own internal operations at no cost under OPL-1. Redistribution is not permitted.

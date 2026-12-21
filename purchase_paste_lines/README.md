# Paste Purchase Lines

![Paste Purchase Lines](static/description/banner.png)

Add supplier order lines to draft or sent requests for quotation.

**Created by [Emity](https://emity.gr/)** · Odoo 17 · OPL-1

## Installation

Add the parent folder to the Odoo addons path. Restart Odoo, update the Apps list and search for purchase_paste_lines. Remove the Apps filter to see technical modules. Install with purchase available.

## Workflow

1. Open a draft or sent RFQ and select Paste Lines.
2. Copy four tab-separated columns without a header. Keep blank cells in place. The wizard checks the barcode first, then the internal reference. If that reference is blank it can use column two as a reference.
3. Apply once and check the document chatter for created or skipped lines. Review vendor prices, taxes and scheduled dates before confirming.

Rows are appended. Repeating a paste creates more lines. Use unique references and positive quantities in the product unit. In Greek number mode a single separator followed by three digits can indicate thousands. Use ungrouped numbers and check the result. The initial unit price is product cost. Check it against the supplier quote.

[Example TSV](example.tsv) — reference, description, barcode, quantity. Use Greek number mode for the decimal comma.

## Support and licensing

info@emity.gr · [License](LICENSE) · [Copyright](COPYRIGHT)

Created and maintained by Emity. Copyright 2026 Emity for its contributions. Original author credit — Ioannis Papadopoulos / Emity. Upon official release by Emity, recipients obtaining this module directly from Emity through its official distribution channels have written permission to use and modify it for their own internal operations at no cost under OPL-1. Redistribution is not permitted.

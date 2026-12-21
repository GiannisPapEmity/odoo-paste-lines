# Paste Lines for Odoo 17

**Created by [Emity](https://emity.gr/)** · Odoo Community 17.0 · Greece

Copy spreadsheet rows directly into quotations, RFQs, draft invoices, bills or open transfers. Install only the modules your team needs. Each module runs independently.

|Module|Purpose|Version|License|
|---|---|---|---|
|[Paste Invoice Lines](account_paste_lines/README.md)|Add items to draft customer invoices and vendor bills.|17.0.1.0.1|[OPL-1](account_paste_lines/LICENSE)|
|[Paste Purchase Lines](purchase_paste_lines/README.md)|Add supplier order lines to draft or sent requests for quotation.|17.0.1.0.1|[OPL-1](purchase_paste_lines/LICENSE)|
|[Paste Sales Lines](sale_paste_lines/README.md)|Add products to a draft quotation from spreadsheet rows.|17.0.1.0.1|[LGPL-3](sale_paste_lines/LICENSE)|
|[Paste Transfer Lines](stock_paste_lines/README.md)|Add product demand to an open inventory transfer.|17.0.1.0.1|[OPL-1](stock_paste_lines/LICENSE)|

## Installation and testing

Use a fresh Odoo 17 database first. Add this repository's root to the addons path, restart Odoo and update the Apps list in developer mode. Remove the Apps filter and search for the module's technical name. See each module's README for examples.

Run the included Odoo tests in a disposable database with the modules installed and the corresponding test tags. The registry tests use simulated data. No production credentials are needed.

## Support

Send the Odoo version, module version and reproduction steps to info@emity.gr. Do not send access credentials, customer records or unredacted logs.

## Licensing

Each module has its own LICENSE and COPYRIGHT files. Emity maintains this distribution.

Only the Sales module uses LGPL-3. The other three modules retain OPL-1. Free pricing does not grant redistribution rights.

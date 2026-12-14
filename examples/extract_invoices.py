import os
from pdf_invoice_extractor import PDFInvoiceExtractorClient

API_KEY = os.getenv("RAPIDAPI_KEY", "YOUR_RAPIDAPI_KEY")
client = PDFInvoiceExtractorClient(api_key=API_KEY)

sample_text = """ACME Cloud Services Inc.
Invoice #INV-2026-8841
Date: 2026-11-15
Billing: accounts@acmecloud.io
Subtotal: \$250.00
Tax (18%): \$45.00
Total Due: \$295.00 USD"""

print("--- Parse Invoice Text ---")
print(client.parse_invoice_text(sample_text))

print("\n--- Parse PDF URL ---")
print(client.parse_pdf_url("https://w3.org"))

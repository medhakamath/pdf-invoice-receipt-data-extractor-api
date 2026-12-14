import base64
import os
import requests
from typing import Any, Dict


class InvoiceExtractorError(Exception):
    """Raised when the PDF Invoice & Receipt Data Extractor API returns an error."""
    pass


class PDFInvoiceExtractorClient:
    """Official Python wrapper for the PDF Invoice & Receipt Data Extractor API on RapidAPI."""

    def __init__(
        self,
        api_key: str,
        host: str = "://rapidapi.com",
        timeout: int = 30,
    ):
        if not api_key:
            raise ValueError("A valid RapidAPI key is required.")
        self.base_url = f"https://{host}"
        self.timeout = timeout
        self.headers = {
            "x-rapidapi-key": api_key,
            "x-rapidapi-host": host,
        }

    def _handle_response(self, response: requests.Response) -> Dict[str, Any]:
        try:
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as e:
            raise InvoiceExtractorError(
                f"API HTTP Error ({response.status_code}): {response.text}"
            ) from e
        except ValueError as e:
            raise InvoiceExtractorError(f"Invalid JSON response: {response.text}") from e

    def parse_invoice_text(self, text: str) -> Dict[str, Any]:
        """Extract structured invoice/receipt fields from raw OCR or plain text."""
        if not text or not isinstance(text, str):
            raise ValueError("A valid invoice text string is required.")

        url = f"{self.base_url}/v1/parse-invoice-text"
        headers = {**self.headers, "Content-Type": "application/json"}
        try:
            response = requests.post(
                url=url,
                headers=headers,
                json={"text": text},
                timeout=self.timeout,
            )
            return self._handle_response(response)
        except requests.exceptions.RequestException as e:
            raise InvoiceExtractorError(f"Network error connecting to RapidAPI: {e}") from e

    def parse_pdf_url(self, pdf_url: str) -> Dict[str, Any]:
        """Download and extract structured invoice/receipt fields from a public PDF URL."""
        if not pdf_url or not isinstance(pdf_url, str):
            raise ValueError("A valid PDF URL is required.")

        url = f"{self.base_url}/v1/parse-pdf-url"
        headers = {**self.headers, "Content-Type": "application/json"}
        try:
            response = requests.post(
                url=url,
                headers=headers,
                json={"pdf_url": pdf_url},
                timeout=self.timeout,
            )
            return self._handle_response(response)
        except requests.exceptions.RequestException as e:
            raise InvoiceExtractorError(f"Network error connecting to RapidAPI: {e}") from e

    def parse_pdf_file(
        self,
        file_path: str,
        as_multipart: bool = True,
        base64_field: str = "file_base64",
    ) -> Dict[str, Any]:
        """Extract structured invoice/receipt data from a local PDF file."""
        if not os.path.isfile(file_path):
            raise FileNotFoundError(f"PDF file not found: {file_path}")

        url = f"{self.base_url}/v1/parse-pdf-file"
        try:
            if as_multipart:
                with open(file_path, "rb") as f:
                    files = {"file": (os.path.basename(file_path), f, "application/pdf")}
                    response = requests.post(
                        url=url,
                        headers=self.headers,
                        files=files,
                        timeout=self.timeout,
                    )
            else:
                with open(file_path, "rb") as f:
                    encoded = base64.b64encode(f.read()).decode("utf-8")
                headers = {**self.headers, "Content-Type": "application/json"}
                response = requests.post(
                    url=url,
                    headers=headers,
                    json={base64_field: encoded, "filename": os.path.basename(file_path)},
                    timeout=self.timeout,
                )
            return self._handle_response(response)
        except requests.exceptions.RequestException as e:
            raise InvoiceExtractorError(f"Network error connecting to RapidAPI: {e}") from e

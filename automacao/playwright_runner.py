from playwright.sync_api import sync_playwright
from typing import List


class PlaywrightRunner:
    def __init__(self, url: str, headless: bool = False, timeout: int = 10000):
        self.url = url
        self.headless = headless
        self.timeout = timeout

    def _fill_field(self, page, selector: str, value: str):
        page.fill(selector, str(value) if value is not None else "")

    def _select_radio(self, page, value: str):
        if value == "sim":
            page.check("#notificarSim")
        else:
            page.check("#notificarNao")

    def run(self, records: List[dict]) -> None:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=self.headless)
            page = browser.new_page()
            page.goto(self.url, timeout=self.timeout)
            for index, record in enumerate(records, start=1):
                print(f"Processando registro {index}/{len(records)}: {record['produto']}")
                self._fill_field(page, "#produto", record["produto"])
                self._fill_field(page, "#fornecedor", record["fornecedor"])
                self._fill_field(page, "#categoria", record["categoria"])
                self._fill_field(page, "#valorUnitario", record["valorUnitario"])
                self._fill_field(page, "#observacao", record["observacao"])
                self._select_radio(page, record["notificar"])
                page.click("button[type='submit']")
                page.wait_for_timeout(300)

                message = page.locator("#message").inner_text().strip()
                print(f"  mensagem recebida: {message}")

            browser.close()

import httpx
import json
import os
from typing import Dict, Any, List, Optional
from .utils import get_env_var, logger, network_retry

class BackendAdapter:
    def __init__(self):
        self.base_url = get_env_var("BACKEND_BASE_URL", "http://localhost:8000")
        self.api_key = get_env_var("BACKEND_API_KEY")
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}" if self.api_key else ""
        }
        self.endpoints = self.load_config()

    def load_config(self) -> Dict[str, str]:
        config_path = os.path.join(os.path.dirname(__file__), "adapter_config.json")
        try:
            with open(config_path, "r") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading adapter config: {e}")
            return {}

    @network_retry()
    async def get_services(self, company_id: int) -> List[Dict[str, Any]]:
        endpoint = self.endpoints.get("get_services", "/api/auth/company/service/")
        url = f"{self.base_url}{endpoint}"
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=self.headers)
            response.raise_for_status()
            return response.json()

    async def check_slots(self, company_id: int, service_id: int, date: str) -> List[str]:
        logger.info(f"Checking slots for company {company_id}, service {service_id} on {date}")
        return ["09:00", "10:00", "11:00", "14:00", "15:00", "16:00"]

    @network_retry()
    async def create_booking(self, company_id: int, booking_data: Dict[str, Any]) -> Dict[str, Any]:
        endpoint = self.endpoints.get("create_booking", "/api/booking/{company_id}/")
        url = f"{self.base_url}{endpoint.format(company_id=company_id)}"
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=booking_data, headers=self.headers)
            response.raise_for_status()
            return response.json()

    @network_retry()
    async def create_payment_link(self, booking_id: int, amount: float, currency: str = "usd") -> str:
        endpoint = self.endpoints.get("create_payment_link", "/api/finance/create-checkout/")
        url = f"{self.base_url}{endpoint}"
        payload = {
            "booking_id": booking_id,
            "amount": amount,
            "currency": currency
        }
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload, headers=self.headers)
            response.raise_for_status()
            data = response.json()
            return data.get("url")

    @network_retry()
    async def verify_payment(self, payment_id: int) -> str:
        endpoint = self.endpoints.get("verify_payment", "/api/finance/payment/{payment_id}/")
        url = f"{self.base_url}{endpoint.format(payment_id=payment_id)}"
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=self.headers)
            response.raise_for_status()
            data = response.json()
            return data.get("status", "unknown")

backend_adapter = BackendAdapter()

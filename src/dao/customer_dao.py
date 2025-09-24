from typing import Optional, List, Dict
from src.config import get_supabase


class CustomerDAO:
    def __init__(self):
        self.sb = get_supabase()

    def create_customer(self, name: str, email: str, phone: str, city: str) -> Optional[Dict]:
        # Insert
        self.sb.table("customers").insert({"name": name, "email": email, "phone": phone, "city": city}).execute()

        # Fetch the inserted customer
        resp = self.sb.table("customers").select("*").eq("email", email).execute()
        return resp.data[0] if resp.data else None
    
    def get_customer_by_id(self, cust_id: int) -> Optional[Dict]:
        resp = self.sb.table("customers").select("*").eq("cust_id", cust_id).execute()
        return resp.data[0] if resp.data else None
    
    def get_customer_by_email(self, email: str) -> Optional[Dict]:
        resp = self.sb.table("customers").select("*").eq("email", email).execute()
        return resp.data[0] if resp.data else None

    def get_customers_by_city(self, city: str) -> Optional[Dict]:
        resp = self.sb.table("customers").select("*").eq("city", city).execute()
        return resp.data[0] if resp.data else None

    def update_customer(self, customer_id: int, fields: Dict) -> Optional[Dict]:
        """
        Update and return the updated customer row.
        """
        self.sb.table("customers").update(fields).eq("cust_id", customer_id).execute()
        resp = self.sb.table("customers").select("*").eq("cust_id", customer_id).limit(1).execute()
        return resp.data[0] if resp.data else None

    def delete_customer(self, customer_id: int) -> Optional[Dict]:
        """
        Delete a customer. Raises ValueError if customer has placed orders.
        Returns the deleted customer row.
        """
        # Check for existing orders
        orders = self.sb.table("orders").select("cust_id").eq("cust_id", customer_id).execute()
        if orders.data:
            raise ValueError(f"Customer with id {customer_id} has placed orders")

        # Fetch row before delete
        resp_before = self.sb.table("customers").select("*").eq("cust_id", customer_id).limit(1).execute()
        row = resp_before.data[0] if resp_before.data else None

        # Delete customer
        self.sb.table("customers").delete().eq("cust_id", customer_id).execute()
        return row

    def list_customers(self, limit: int = 100) -> List[Dict]:
        resp = self.sb.table("customers").select("*").order("cust_id", desc=False).limit(limit).data
        return resp or []

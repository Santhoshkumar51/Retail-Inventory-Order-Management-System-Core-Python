from typing import Optional, List, Dict
from src.config import get_supabase
from src.dao.product_dao import ProductDAO

class OrderDAO:
    def __init__(self):
        self._sb = get_supabase()
        self.productdao=ProductDAO()

    def place_order(self, cust_id:int, total_amount,prod_list:List[Dict]) -> Optional[Dict]:
        
        record={"cust_id":cust_id,"status":"PLACED","total_amount":total_amount}
        resp = self._sb.table("orders").insert(record).execute()
        # Fetch the inserted order
        resp = self._sb.table("orders").select("*").eq("cust_id", cust_id).order("cust_id",desc=True).limit(1).execute().data
        order=resp[0]
        for item in prod_list:
            item_record={
                "order_id":order["order_id"],
                "cust_id":cust_id,
                "quantity":item["quantity"],
                "price":item["price"]
            }
            self._sb.table("order_items").insert(item_record).execute()
        order["items"]=prod_list
        return order if order else None
    
    def get_order_by_id(self, order_id: int) -> Optional[Dict]:
        resp = self.sb.table("orders").select("*").eq("order_id", order_id).execute().data
        order=resp[0]
        if not order:
            return None
        order_items=self._sb.table("order_items").select("*").eq("order_id",order_id).execute().data
        order["items"]=order_items[0] or []
        return order
    
    def cancel_order(self, order_id: int) -> Optional[Dict]:
        """
        Delete a order. Raises ValueError if customer has placed orders.
        Returns the deleted customer row.
        """
        # Check for existing orders
        orders = self._sb.table("orders").update({"status":"CANCELLED"}).execute()
        return self.get_order_by_id(order_id)
    def list_orders(self, limit: int = 100) -> List[Dict]:
        resp = self._sb.table("orders").select("*").order("order_id", desc=False).limit(limit).data
        return resp or []

from typing import List, Dict
from src.dao.order_dao import OrderDAO
from src.dao.customer_dao import CustomerDAO
from src.dao.payment_dao import PaymentDAO
from src.dao.product_dao import ProductDAO
class OrderError(Exception):
    pass


class OrderService:
    def __init__(self):
        self.dao = OrderDAO()  # use the OOP DAO instance if you refactored DAO
        self.customerdao=CustomerDAO()
        self.productdao=ProductDAO()
        self.paymentdao=PaymentDAO()
    def create_order(self, cust_id:int, prod_list:list[Dict]) -> Dict:
        """
        Validate and place order.
        Raises ProductError on validation failure.
        """
        if(not self.customerdao.get_customer_by_id(cust_id)):
            raise OrderError(f"customer with id {cust_id} doesn't exist")
        if(len(prod_list)==0):
            raise OrderError(f"product list is empty try adding some products")
        totalAmount=0
        for item in prod_list:
            prod=self.productdao.get_product_by_id(item["prod_id"])
            if(not prod):
                raise OrderError(f"product with id {item['prod_id']} doesn't exist")
            if(prod["stock"]<item["quantity"]):
                raise OrderError(f"stock of product with id {item['prod_id']} is less than the customer required")
            totalAmount+=prod["price"]*item["quantity"]
            item["price"]=prod["price"]
        self.dao.place_order(cust_id,totalAmount)
        for item in prod_list:
            new_stock = prod["stock"] - item["quantity"]
            self.customerdao.update_product(item["prod_id"], {"stock": new_stock})
         # Create order
        order = self.customerdao.create_order(cust_id, totalAmount,prod_list)
        # Create pending payment
        self.paymentdao.create_payment(order["order_id"], totalAmount)
        return order

    def cancel_order(self, order_id: int) -> Dict:
        p = self.dao.get_order_by_id(order_id)
        if not p:
            raise OrderError(f"order with id {order_id} is not found")
        if(p["status"]!="PLACED"):
            raise OrderError(f"can cancel only placed orders order with id {order_id} is not PLACED")
        for item in p["items"]:
            prod=self.productdao.get_product_by_id(item["prod_id"])
            self.productdao.update_product(item["prod_id"],{"stock":prod["stock"]+item["quantity"]})
        return self.dao.cancel_order(order_id)

    def get_order_details(self,order_id: int)->Dict:
        order = self.dao.get_order_by_id(order_id)
        if not order:
            raise OrderError("Order not found")
        return order
    def list_orders(self)->List[Dict]:
        orders=self.dao.list_orders()
        return orders if orders else []
        
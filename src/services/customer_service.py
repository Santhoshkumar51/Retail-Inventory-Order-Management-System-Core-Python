from typing import List, Dict
from src.dao.customer_dao import CustomerDAO


class CustomerError(Exception):
    pass


class CustomerService:
    def __init__(self):
        self.dao = CustomerDAO()  # use the OOP DAO instance if you refactored DAO

    def add_customer(self, name: str, email: str, phone: str, city: str) -> Dict:
        """
        Validate and insert a new customer.
        Raises ProductError on validation failure.
        """
        # Check if email already exists
        resp = self.dao.get_customer_by_email(email)
        if resp:
            raise CustomerError(f"Customer with email {email} already exists")
        return self.dao.create_customer(name, email, phone, city)

    def delete_customer(self, customer_id: int) -> Dict:
        p = self.dao.get_customer_by_id(customer_id)
        if not p:
            raise CustomerError(f"Customer with id {customer_id} is not found")
        return self.dao.delete_customer(customer_id)
    def update_customer(self,customer_id:int,fields:Dict)->Dict:
        p=self.dao.get_customer_by_id(customer_id)
        if not p:
            raise CustomerError(f"Customer with id {customer_id} is not found")
        return self.dao.update_customer(customer_id,fields)
    def get_all_customers(self) -> List[Dict]:
        #all_products = self.dao.list_products(limit=100)
        customers=self.dao.list_customers()
        if customers:
            return customers
        else:
            print("There are no customers")
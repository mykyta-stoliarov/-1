"""Legacy code (before refactoring) - variant 4.

A typical "God Object": a single method validates a restock order,
calculates the supplier discount, takes the payment, saves the order
to MySQL and e-mails the warehouse manager.

The file is kept unchanged as a reference for the code review in README.md.
"""


class InventoryOrderProcessor:
    def process_order(self, order, payment_type):
        # 1. Validation of the restock order
        if len(order.items) == 0:
            raise Exception("Order is empty")

        # 2. Supplier discount by contract type (OCP violation)
        discount = 0
        if order.contract_type == "VIP":
            discount = 0.2
        elif order.contract_type == "Standard":
            discount = 0.05

        total = sum(item.price for item in order.items) * (1 - discount)

        # 3. Payment (OCP and DIP violation)
        if payment_type == "CreditCard":
            print(f"Processing credit card payment for {total}")
            # Stripe API call...
        elif payment_type == "Crypto":
            print(f"Processing crypto payment for {total}")
            # Coinbase API call...

        # 4. Saving to the database (SRP and DIP violation)
        print(f"Saving restock order {order.id} to MySQL Database...")

        # 5. Notification of the warehouse manager (SRP violation)
        print(f"Sending Email to {order.manager_email}: "
              f"Restock order is processed.")

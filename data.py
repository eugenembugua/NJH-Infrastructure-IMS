import uuid
import csv
from datetime import datetime
import os

class InventoryItem:
    def __init__(self, item_id, name, quantity, price, location, lead_time=5, sku=None):
        self.item_id = item_id
        self.name = name
        self.quantity = quantity
        self.price = price
        self.location = location
        self.lead_time = lead_time
        self.sku = sku if sku else str(uuid.uuid4())
        self.valuation = self.quantity * self.price

class InventoryManager:
    def __init__(self, file, log_file="audit.log"):
        self.file = file
        self.log_file = log_file
        self.inventory = []
        self.next_item_id = 1
        
    def log_action(self, user, action, details):
        """Records every system change for security and forecasting."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] USER: {user} | ACTION: {action} | DETAILS: {details}\n"
        with open(self.log_file, "a") as f:
            f.write(log_entry)

    def load_inventory(self):
        try:
            if os.path.exists(self.file):
                with open(self.file, "r") as f:
                    reader = csv.DictReader(f)
                    self.inventory = [
                        InventoryItem(
                            int(row["ItemID"]), row["Name"], int(row["Quantity"]), 
                            float(row["Price"]), row["Location"], int(row["LeadTime"]), row["SKU"]
                        ) for row in reader
                    ]
                    if self.inventory:
                        self.next_item_id = max(item.item_id for item in self.inventory) + 1
        except (FileNotFoundError, KeyError, ValueError):
            pass

    def save_inventory(self):
        with open(self.file, "w", newline='') as fl:
            fieldnames = ["ItemID", "Name", "Quantity", "Price", "Location", "LeadTime", "SKU"]
            writer = csv.DictWriter(fl, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows([
                {
                    "ItemID": i.item_id, "Name": i.name, "Quantity": i.quantity, 
                    "Price": i.price, "Location": i.location, "LeadTime": i.lead_time, "SKU": i.sku
                } for i in self.inventory
            ])

    def add_item(self, name, quantity, price, location, lead_time, user):
        """Adds hardware and logs who performed the entry."""
        item = InventoryItem(self.next_item_id, name, quantity, price, location, lead_time)
        self.inventory.append(item)
        
        #Log the addition
        self.log_action(user, "ADD_ITEM", f"Added {name} (Qty: {quantity}, Loc: {location})")
        
        self.next_item_id += 1
        self.save_inventory()

    def delete_item(self, item_id, user):
        """Removes hardware and logs the deletion for the audit trail."""
        #Find the item name before it's gone for better logging
        target_item = next((i for i in self.inventory if i.item_id == item_id), None)
        
        if target_item:
            item_name = target_item.name
            self.inventory = [i for i in self.inventory if i.item_id != item_id]
            self.log_action(user, "DELETE_ITEM", f"Deleted {item_name} (ID: {item_id})")
            self.save_inventory()
            return True
        return False
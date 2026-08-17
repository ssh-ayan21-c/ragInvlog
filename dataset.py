import json
import random
from datetime import datetime, timedelta

def main():
    random.seed(42)
    suppliers = ["Meridian Supplies", "Alpha Corp", "Omega Logistics", "Delta Inc", "Meridian Supplies", "Alpha Corp"]
    
    inventory_log = []
    current_stock = 1000
    start_date = datetime(2023, 1, 1)
    
    for i in range(350):
        date_str = (start_date + timedelta(days=i)).strftime("%d %B")
        supplier = random.choice(suppliers)
        qty = random.choice([50, 100, 150, 200, 450, 50, 100])
        is_in = random.choice([True, False])
        
        if not is_in and qty > current_stock:
            qty = current_stock // 2
            
        if is_in:
            current_stock += qty
        else:
            current_stock -= qty
            
        record_id = f"R{random.randint(10000000, 99999999)}"
        
        movement = {
            "date": date_str,
            "supplier": supplier,
            "quantity": qty,
            "direction": "in" if is_in else "out",
            "record_id": record_id,
            "stock_level": current_stock
        }
        inventory_log.append(movement)
        
    with open("inventory_log.json", "w") as f:
        json.dump(inventory_log, f, indent=2)
        
    eval_set = []
    
    for i in range(100):
        record = inventory_log[i]
        
        q_atomic = f"What was the stock level after the {record['quantity']}-unit shipment {'from' if record['direction'] == 'in' else 'to'} {record['supplier']} on {record['date']}?"
        eval_set.append({
            "id": f"q_atomic_{i}",
            "kind": "atomic",
            "conversation": [q_atomic],
            "answer": str(record["stock_level"]),
            "answer_field": "stock_level",
            "record_id": record["record_id"]
        })
        
        conv = [
            f"Was there a shipment of {record['quantity']} units {'from' if record['direction'] == 'in' else 'to'} {record['supplier']} on {record['date']}?",
            "Yes, there was.",
            "What was the stock level right after it?"
        ]
        eval_set.append({
            "id": f"q_pronoun_{i}",
            "kind": "pronoun",
            "conversation": conv,
            "answer": str(record["stock_level"]),
            "answer_field": "stock_level",
            "record_id": record["record_id"]
        })
        
    month_counts = {}
    for r in inventory_log:
        month = r["date"].split()[1]
        if r["direction"] == "out":
            month_counts[month] = month_counts.get(month, 0) + r["quantity"]
            
    for i, (month, total) in enumerate(list(month_counts.items())[:20]):
        eval_set.append({
            "id": f"q_agg_{i}",
            "kind": "aggregate",
            "conversation": [f"How many units were shipped out in {month}?"],
            "answer": str(total),
            "answer_field": "aggregate",
            "record_id": "NONE"
        })
        
    for i in range(30):
        eval_set.append({
            "id": f"q_fixed_{i}",
            "kind": "fixed",
            "conversation": ["What is the warehouse code?"],
            "answer": "WH-42",
            "answer_field": "fixed",
            "record_id": "NONE"
        })
        
    with open("eval_set.json", "w") as f:
        json.dump(eval_set, f, indent=2)

if __name__ == "__main__":
    main()

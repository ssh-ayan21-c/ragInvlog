import pytest
from pipeline import retrieve_baseline, retrieve_improved

def test_pronoun_follow_up():
    log = [
        {"date": "3 June", "supplier": "Meridian Supplies", "quantity": 450, "direction": "in", "record_id": "R123", "stock_level": 1450},
        {"date": "4 June", "supplier": "Alpha Corp", "quantity": 100, "direction": "out", "record_id": "R124", "stock_level": 1350}
    ]
    conv = [
        "Was there a shipment of 450 units from Meridian Supplies on 3 June?",
        "Yes, there was.",
        "What was the stock level right after it?"
    ]
    
    res_base = retrieve_baseline(conv[-1], log)
    
    res_imp = retrieve_improved(conv, log)
    assert res_imp["record_id"] == "R123"

def test_disambiguation():
    log = [
        {"date": "3 June", "supplier": "Meridian Supplies", "quantity": 100, "direction": "in", "record_id": "R111", "stock_level": 1100},
        {"date": "4 June", "supplier": "Alpha Corp", "quantity": 100, "direction": "in", "record_id": "R222", "stock_level": 1200}
    ]
    q = ["What was the stock level after the 100-unit shipment from Alpha Corp on 4 June?"]
    
    res = retrieve_improved(q, log)
    assert res["record_id"] == "R222"

def test_no_usable_signal():
    log = [
        {"date": "3 June", "supplier": "Meridian Supplies", "quantity": 100, "direction": "in", "record_id": "R111", "stock_level": 1100}
    ]
    q = ["Something completely random???"]
    res = retrieve_improved(q, log)
    # graceful degradation
    assert res is None or res["record_id"] == "R111"

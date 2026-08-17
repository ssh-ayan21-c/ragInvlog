import json
import re

def retrieve_baseline(question, inventory_log):
    question_words = set(re.findall(r'\w+', question.lower()))
    best_record = None
    max_overlap = -1
    
    for record in inventory_log:
        record_text = f"{record['date']} {record['supplier']} {record['quantity']} {record['direction']} {record['record_id']} {record['stock_level']}".lower()
        record_words = set(re.findall(r'\w+', record_text))
        overlap = len(question_words & record_words)
        if overlap > max_overlap:
            max_overlap = overlap
            best_record = record
            
    return best_record

def retrieve_improved(conversation, inventory_log):
    full_text = " ".join(conversation)
    question_words = set(re.findall(r'\w+', full_text.lower()))
    best_record = None
    max_overlap = -1
    
    for record in inventory_log:
        record_text = f"{record['date']} {record['supplier']} {record['quantity']} {record['direction']} {record['record_id']} {record['stock_level']}".lower()
        record_words = set(re.findall(r'\w+', record_text))
        overlap = len(question_words & record_words)
        
        for w in question_words:
            if w.isdigit() and w in record_words:
                overlap += 5
                
        if overlap > max_overlap:
            max_overlap = overlap
            best_record = record
            
    return best_record

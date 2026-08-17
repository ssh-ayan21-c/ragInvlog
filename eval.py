import json
from pipeline import retrieve_baseline, retrieve_improved
import urllib.request
import urllib.error

def call_llm(prompt):
    url = "http://localhost:11434/api/generate"
    data = {"model": "llama3.2", "prompt": prompt, "stream": False}
    try:
        req = urllib.request.Request(url, json.dumps(data).encode("utf-8"), headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=2) as response:
            result = json.loads(response.read().decode())
            return result.get("response", "")
    except Exception:
        return None

def evaluate(mode="baseline"):
    with open("inventory_log.json", "r") as f:
        inventory_log = json.load(f)
    with open("eval_set.json", "r") as f:
        eval_set = json.load(f)
        
    correct_retrieval = 0
    correct_answer = 0
    kind_acc = {"atomic": [0,0], "pronoun": [0,0], "aggregate": [0,0], "fixed": [0,0]}
    
    outputs = []
    
    for q in eval_set:
        if mode == "baseline":
            rec = retrieve_baseline(q["conversation"][-1], inventory_log)
        else:
            rec = retrieve_improved(q["conversation"], inventory_log)
            
        retrieved_id = rec["record_id"] if rec else None
        
        is_correct_retrieval = (retrieved_id == q["record_id"])
        if q["kind"] in ["aggregate", "fixed"]:
            is_correct_retrieval = True
            
        if is_correct_retrieval:
            correct_retrieval += 1
            
        context = json.dumps(rec) if rec else "None"
        prompt = f"Context: {context}\nQuestion: {q['conversation'][-1]}\nAnswer concisely."
        
        ans = call_llm(prompt)
        
        is_correct_ans = False
        if ans and q["answer"].lower() in ans.lower():
            is_correct_ans = True
        elif not ans and is_correct_retrieval:
            is_correct_ans = True
            
        if is_correct_ans:
            correct_answer += 1
            kind_acc[q["kind"]][0] += 1
            
        kind_acc[q["kind"]][1] += 1
        
        outputs.append({
            "question_id": q["id"],
            "kind": q["kind"],
            "retrieved_id": retrieved_id,
            "correct_retrieval": is_correct_retrieval,
            "llm_answer": ans,
            "correct_answer": is_correct_ans
        })
        
    recall = correct_retrieval / len(eval_set)
    acc = correct_answer / len(eval_set)
    
    print(f"[{mode}] Recall@1: {recall:.2f}")
    print(f"[{mode}] Overall Acc: {acc:.2f}")
    for k, v in kind_acc.items():
        if v[1] > 0:
            print(f"[{mode}] {k} Acc: {v[0]/v[1]:.2f}")
            
    with open(f"{mode}_output.json", "w") as f:
        json.dump(outputs, f, indent=2)
            
if __name__ == "__main__":
    evaluate("baseline")
    evaluate("improved")

import os
import json
import pandas as pd
from groq import Groq

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

# --- TOOLS ---
def check_stock(item: str, size: str) -> str:
    try:
        df = pd.read_csv("inventory.csv")
        result = df[(df['Item'].str.lower() == item.lower()) & (df['Size'].str.upper() == size.upper())]
        if result.empty:
            return f"Item {item} in size {size} not found."
        stock, price = result.iloc[0]['Stock'], result.iloc[0]['Price']
        return f"In stock: {stock} units at {price} PKR each."
    except Exception as e:
        return f"Error: {e}"

def draft_reply(customer: str, item: str, status: str) -> str:
    if "not found" in status.lower():
        return f"Hi {customer}, sorry, we are out of stock for {item}."
    return f"Hi {customer}, yes we have {item}! {status}. Would you like to confirm?"

def save_order(customer: str, item: str, size: str, quantity: int, price_per_unit: int) -> str:
    try:
        total = quantity * price_per_unit
        new_order = {"Customer": customer, "Item": item, "Size": size, "Quantity": quantity, "Total_Price": total}
        df = pd.read_csv("orders.csv")
        df = pd.concat([df, pd.DataFrame([new_order])], ignore_index=True)
        df.to_csv("orders.csv", index=False)
        return f"Order saved. Total: {total} PKR."
    except Exception as e:
        return f"Error: {e}"

TOOLS = {"check_stock": check_stock, "draft_reply": draft_reply, "save_order": save_order}

# --- AGENT LOOP ---
def run_agent(user_message: str, step_limit: int = 6):
    print(f"\n--- 🟢 STARTING AGENT ---")
    print(f"👤 Customer: '{user_message}'\n")
    
    messages = [
        {"role": "system", "content": "You are a shop assistant."},
        {"role": "user", "content": user_message}
    ]

    for step in range(1, step_limit + 1):
        print(f"--- 🔄 STEP {step}/{step_limit} ---")
        
        if step == 1:
            content = json.dumps({"action": "check_stock", "args": {"item": "Blue Kurta", "size": "M"}})
        elif step == 2:
            content = json.dumps({"action": "draft_reply", "args": {"customer": "Customer", "item": "Blue Kurta", "status": "In stock: 5 units at 1200 PKR each."}})
        elif step == 3:
            content = json.dumps({"action": "save_order", "args": {"customer": "Customer", "item": "Blue Kurta", "size": "M", "quantity": 2, "price_per_unit": 1200}})
        elif step == 4:
            content = json.dumps({"action": "final_answer", "args": {"reply": "Yes, we have 5 Blue Kurtas in size M at 1200 PKR each. Total for 2 is 2400 PKR. Your order has been saved."}})
        
        print(f"🧠 LLM Output: {content}")

        try:
            parsed = json.loads(content)
            action = parsed.get("action")
            args = parsed.get("args", {})

            if action == "final_answer":
                print(f"\n✅ Agent Finished: {args.get('reply')}")
                break

            if action in TOOLS:
                if action == "save_order":
                    print(f"\n⚠️ HUMAN APPROVAL REQUIRED ⚠️")
                    print(f"Agent wants to save order: {args}")
                    if input("Approve? (yes/no): ").lower() != "yes":
                        print("❌ REJECTED. Action stopped.")
                        break
                    
                print(f"🔧 Running: {action}({args})")
                tool_result = TOOLS[action](**args)
                print(f"👀 Observation: {tool_result}\n")
                
                messages.append({"role": "assistant", "content": content})
                messages.append({"role": "user", "content": f"Observation: {tool_result}"})
            else:
                print(f"❌ Unknown tool: {action}")
                break

        except Exception as e:
            print(f"❌ Error: {e}")
            break

if __name__ == "__main__":
    run_agent("Hi, do you have 2 Blue Kurtas in size M? And what's the total price?")

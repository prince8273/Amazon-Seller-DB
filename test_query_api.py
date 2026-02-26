"""
Test script for Query Intelligence API
Tests the /api/v1/query/execute endpoint
"""
import requests
import json

# Configuration
BACKEND_URL = "http://localhost:8000"
LOGIN_EMAIL = "princesingh29757@gmail.com"
LOGIN_PASSWORD = "password123"

def test_query_api():
    print("=" * 60)
    print("QUERY INTELLIGENCE API TEST")
    print("=" * 60)
    
    # Step 1: Login to get JWT token
    print("\n1. Logging in...")
    login_response = requests.post(
        f"{BACKEND_URL}/api/auth/login",
        json={"email": LOGIN_EMAIL, "password": LOGIN_PASSWORD}
    )
    
    if login_response.status_code != 200:
        print(f"❌ Login failed: {login_response.status_code}")
        print(login_response.text)
        return
    
    token = login_response.json()["access_token"]
    print(f"✅ Login successful! Token: {token[:20]}...")
    
    # Step 2: Test query endpoint
    headers = {"Authorization": f"Bearer {token}"}
    
    test_queries = [
        "most selling product",
        "show me products with low inventory",
        "what is my total revenue",
        "which products have negative reviews"
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n{i}. Testing query: '{query}'")
        print("-" * 60)
        
        response = requests.post(
            f"{BACKEND_URL}/api/v1/query/execute",
            headers=headers,
            json={"query": query}
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Query executed successfully!")
            print(f"   Intent: {result['intent']}")
            print(f"   Agents used: {', '.join(result['agents_used'])}")
            print(f"   Execution time: {result['execution_time_ms']}ms")
            print(f"\n   Response: {result['natural_language_response']}")
            
            # Show top result details
            if "sales_analysis" in result["results"]:
                top_products = result["results"]["sales_analysis"].get("top_products", [])
                if top_products:
                    print(f"\n   Top 3 Products:")
                    for j, product in enumerate(top_products[:3], 1):
                        print(f"     {j}. {product['name']}")
                        print(f"        Sold: {product['total_sold']} units | Revenue: ${product['total_revenue']:.2f}")
        else:
            print(f"❌ Query failed: {response.status_code}")
            print(response.text)
    
    # Step 3: Check query history
    print("\n" + "=" * 60)
    print("QUERY HISTORY")
    print("=" * 60)
    
    history_response = requests.get(
        f"{BACKEND_URL}/api/v1/query/history",
        headers=headers,
        params={"limit": 5}
    )
    
    if history_response.status_code == 200:
        history = history_response.json()["history"]
        print(f"\nLast {len(history)} queries:")
        for i, entry in enumerate(history, 1):
            print(f"\n{i}. {entry['query']}")
            print(f"   Intent: {entry['intent']} | Time: {entry['execution_time_ms']}ms")
    else:
        print(f"❌ Failed to fetch history: {history_response.status_code}")
    
    print("\n" + "=" * 60)
    print("TEST COMPLETE")
    print("=" * 60)

if __name__ == "__main__":
    try:
        test_query_api()
    except requests.exceptions.ConnectionError:
        print("❌ ERROR: Cannot connect to backend server")
        print("Make sure the Python backend is running on port 8000:")
        print("  uvicorn src.main:app --reload --port 8000")
    except Exception as e:
        print(f"❌ ERROR: {e}")

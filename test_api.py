import requests
import traceback
import json

try:
    r = requests.post('http://localhost:8181/api/query', json={
        'question': '你好', 
        'top_k': 3,
        'use_cache': False,
        'include_sources': True
    }, timeout=60)
    print(f"Status: {r.status_code}")
    if r.status_code == 200:
        print(f"Response: {json.dumps(r.json(), ensure_ascii=False, indent=2)}")
    else:
        print(f"Error Response: {r.text}")
        print(f"Headers: {r.headers}")
except requests.exceptions.Timeout:
    print("Request timeout!")
except Exception as e:
    print(f"Error: {e}")
    traceback.print_exc()

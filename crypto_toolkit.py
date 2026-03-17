import socket
import string
from concurrent.futures import ThreadPoolExecutor, as_completed


def caesar_encrypt(text: str, shift: int) -> str:
    result = []
    shift %= 26
    for ch in text:
        if ch.isalpha():
            base = 'A' if ch.isupper() else 'a'
            result.append(chr((ord(ch) - ord(base) + shift) % 26 + ord(base)))
        else:
            result.append(ch)
    return ''.join(result)


def caesar_decrypt(text: str, shift: int) -> str:
    return caesar_encrypt(text, -shift)


def vigenere_encrypt(plain: str, key: str) -> str:
    if not key.isalpha():
        raise ValueError('Key must contain only letters.')
    key = key.lower()
    result = []
    j = 0
    for ch in plain:
        if ch.isalpha():
            base = 'A' if ch.isupper() else 'a'
            offset = ord(key[j % len(key)]) - ord('a')
            result.append(chr((ord(ch) - ord(base) + offset) % 26 + ord(base)))
            j += 1
        else:
            result.append(ch)
    return ''.join(result)


def vigenere_decrypt(cipher: str, key: str) -> str:
    if not key.isalpha():
        raise ValueError('Key must contain only letters.')
    key = key.lower()
    result = []
    j = 0
    for ch in cipher:
        if ch.isalpha():
            base = 'A' if ch.isupper() else 'a'
            offset = ord(key[j % len(key)]) - ord('a')
            result.append(chr((ord(ch) - ord(base) - offset) % 26 + ord(base)))
            j += 1
        else:
            result.append(ch)
    return ''.join(result)


def rail_fence_encrypt(text: str, key: int) -> str:
    if key < 2:
        raise ValueError('Key must be at least 2 for rail fence.')
    rails = [''] * key
    row = 0
    direction = 1
    for ch in text:
        rails[row] += ch
        if row == 0:
            direction = 1
        elif row == key - 1:
            direction = -1
        row += direction
    return ''.join(rails)


def rail_fence_decrypt(cipher: str, key: int) -> str:
    if key < 2:
        raise ValueError('Key must be at least 2 for rail fence.')
    n = len(cipher)
    rail_len = [0] * key
    row = 0
    direction = 1
    for _ in range(n):
        rail_len[row] += 1
        if row == 0:
            direction = 1
        elif row == key - 1:
            direction = -1
        row += direction
    rails = []
    idx = 0
    for r in range(key):
        rails.append(cipher[idx:idx + rail_len[r]])
        idx += rail_len[r]
    result = []
    pointers = [0] * key
    row = 0
    direction = 1
    for _ in range(n):
        result.append(rails[row][pointers[row]])
        pointers[row] += 1
        if row == 0:
            direction = 1
        elif row == key - 1:
            direction = -1
        row += direction
    return ''.join(result)


def mod_inv(a: int, m: int) -> int:
    a = a % m
    for x in range(1, m):
        if (a * x) % m == 1:
            return x
    raise ValueError('No modular inverse for {} mod {}'.format(a, m))


def hill_encrypt(text: str, matrix: list, modulus: int = 26) -> str:
    clean = ''.join(ch for ch in text.lower() if ch.isalpha())
    if len(clean) % 2 != 0:
        clean += 'x'
    result = []
    for i in range(0, len(clean), 2):
        pair = [ord(clean[i]) - ord('a'), ord(clean[i + 1]) - ord('a')]
        c0 = (matrix[0][0] * pair[0] + matrix[0][1] * pair[1]) % modulus
        c1 = (matrix[1][0] * pair[0] + matrix[1][1] * pair[1]) % modulus
        result.append(chr(c0 + ord('a')))
        result.append(chr(c1 + ord('a')))
    return ''.join(result)


def hill_decrypt(cipher: str, matrix: list, modulus: int = 26) -> str:
    if len(cipher) % 2 != 0:
        raise ValueError('Ciphertext length must be even for 2x2 Hill cipher.')
    det = matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0]
    det %= modulus
    inv_det = mod_inv(det, modulus)
    inv_matrix = [
        [(matrix[1][1] * inv_det) % modulus, (-matrix[0][1] * inv_det) % modulus],
        [(-matrix[1][0] * inv_det) % modulus, (matrix[0][0] * inv_det) % modulus],
    ]
    result = []
    for i in range(0, len(cipher), 2):
        pair = [ord(cipher[i]) - ord('a'), ord(cipher[i + 1]) - ord('a')]
        p0 = (inv_matrix[0][0] * pair[0] + inv_matrix[0][1] * pair[1]) % modulus
        p1 = (inv_matrix[1][0] * pair[0] + inv_matrix[1][1] * pair[1]) % modulus
        result.append(chr(p0 + ord('a')))
        result.append(chr(p1 + ord('a')))
    return ''.join(result)


def scan_port(target: str, port: int, timeout: float) -> bool:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(timeout)
    try:
        return sock.connect_ex((target, port)) == 0
    finally:
        sock.close()


def run_port_scanner():
    host = input('Target IP / hostname: ').strip()
    try:
        start_port = int(input('Start port [1]: ') or 1)
        end_port = int(input('End port [1024]: ') or 1024)
        timeout = float(input('Timeout seconds [0.8]: ') or 0.8)
    except ValueError:
        print('Invalid numeric input, try again.')
        return
    if start_port < 1 or end_port < start_port or end_port > 65535:
        print('Port range invalid. Use 1-65535 and start <= end.')
        return
    try:
        host = socket.gethostbyname(host)
    except socket.gaierror:
        print('Could not resolve host.')
        return
    ports = list(range(start_port, end_port + 1))
    open_ports = []
    closed_ports = []
    max_workers = min(120, max(10, len(ports)))
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_port = {executor.submit(scan_port, host, p, timeout): p for p in ports}
        for future in as_completed(future_to_port):
            port = future_to_port[future]
            try:
                if future.result():
                    open_ports.append(port)
                else:
                    closed_ports.append(port)
            except Exception:
                closed_ports.append(port)
    open_ports.sort()
    print(f"Scan complete: {len(open_ports)} open, {len(closed_ports)} closed")
    if open_ports:
        print('Open ports:')
        print(', '.join(str(p) for p in open_ports))


def run_crypto_menu():
    while True:
        print('\nCrypto options:')
        print('1) Caesar Encrypt')
        print('2) Caesar Decrypt')
        print('3) Vigenere Encrypt')
        print('4) Vigenere Decrypt')
        print('5) Rail Fence Encrypt')
        print('6) Rail Fence Decrypt')
        print('7) Hill Encrypt (2x2)')
        print('8) Hill Decrypt (2x2)')
        print('9) Back')
        choice = input('Choice: ').strip()
        if choice == '9':
            return
        text = input('Enter text: ').strip()
        try:
            if choice == '1':
                shift = int(input('Shift: ').strip())
                print('Output:', caesar_encrypt(text, shift))
            elif choice == '2':
                shift = int(input('Shift: ').strip())
                print('Output:', caesar_decrypt(text, shift))
            elif choice == '3':
                key = input('Key: ').strip()
                print('Output:', vigenere_encrypt(text, key))
            elif choice == '4':
                key = input('Key: ').strip()
                print('Output:', vigenere_decrypt(text, key))
            elif choice == '5':
                rails = int(input('Rails: ').strip())
                print('Output:', rail_fence_encrypt(text, rails))
            elif choice == '6':
                rails = int(input('Rails: ').strip())
                print('Output:', rail_fence_decrypt(text, rails))
            elif choice == '7':
                print('Enter 2x2 matrix row-wise: a b c d')
                items = input('Matrix values separated by spaces: ').split()
                if len(items) != 4:
                    raise ValueError('Need exactly 4 values')
                m = [[int(items[0]), int(items[1])], [int(items[2]), int(items[3])]]
                print('Output:', hill_encrypt(text, m))
            elif choice == '8':
                print('Enter 2x2 matrix row-wise: a b c d')
                items = input('Matrix values separated by spaces: ').split()
                if len(items) != 4:
                    raise ValueError('Need exactly 4 values')
                m = [[int(items[0]), int(items[1])], [int(items[2]), int(items[3])]]
                print('Output:', hill_decrypt(text, m))
            else:
                print('Invalid choice.')
        except Exception as exc:
            print('Error:', exc)


def main():
    print('=== Simple Crypto + Port Scanner Toolkit ===')
    while True:
        print('\nMain menu:')
        print('1) Port Scanner')
        print('2) Crypto Module')
        print('3) Exit')
        choice = input('Choice: ').strip()
        if choice == '1':
            run_port_scanner()
        elif choice == '2':
            run_crypto_menu()
        elif choice == '3':
            print('Goodbye.')
            break
        else:
            print('Invalid choice.')


if __name__ == '__main__':
    main()

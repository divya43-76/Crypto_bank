import socket
import decimal
from concurrent.futures import ThreadPoolExecutor, as_completed

from django.shortcuts import redirect, render, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse

from .models import BankAccount, Transaction


def home(request):  
  """Banking home page.

  This view serves as the default root page. For anonymous users it displays the
  cybersecurity demo dashboard (features list). For authenticated users it also
  includes bank account info and transaction history.
  """
  if request.user.is_anonymous:
    return render(request, 'bank/dashboard.html')
  
  account = BankAccount.objects.get(owner=request.user)
  transactions = Transaction.objects.filter(bank_account=account).order_by('-transaction_date')

  if request.method == 'POST':
    amount = decimal.Decimal(request.POST['amount'])
    note = request.POST['note']
    transaction_type = request.POST['type']
    if transaction_type == 'Deposit':
      account.balance += amount
      transaction = Transaction(bank_account=account, amount=amount, note=note, type=transaction_type)
    else:
      account.balance -= amount
      transaction = Transaction(bank_account=account, amount=-amount, note=note, type=transaction_type)
    account.save()
    transaction.save()

  context = {
    'account': account,
    'transactions': transactions
  }
  return render(request, 'bank/dashboard.html', context)


def cyber_home(request):
    """Entry point for the Cybersecurity Demo Suite.

    Historically this rendered a separate landing page, but the canonical
    experience is now the dashboard shown at the root route.
    """
    return redirect('home')


def dashboard(request):
    """Dashboard showing all cybersecurity demo features."""
    if request.user.is_anonymous:
        return render(request, 'bank/dashboard.html')

    account = BankAccount.objects.get(owner=request.user)
    transactions = Transaction.objects.filter(bank_account=account).order_by('-transaction_date')
    return render(request, 'bank/dashboard.html', {
        'account': account,
        'transactions': transactions
    })


def bank_dashboard(request):
    """Banking dashboard for authenticated users."""
    if not request.user.is_authenticated:
        return redirect('login')
    
    account = BankAccount.objects.get(owner=request.user)
    transactions = Transaction.objects.filter(bank_account=account).order_by('-transaction_date')

    if request.method == 'POST':
        amount = decimal.Decimal(request.POST['amount'])
        note = request.POST['note']
        transaction_type = request.POST['type']
        if transaction_type == 'Deposit':
            account.balance += amount
            transaction = Transaction(bank_account=account, amount=amount, note=note, type=transaction_type)
        else:
            account.balance -= amount
            transaction = Transaction(bank_account=account, amount=-amount, note=note, type=transaction_type)
        account.save()
        transaction.save()

    context = {
        'account': account,
        'transactions': transactions
    }
    return render(request, 'bank/bank_dashboard.html', context)


@login_required
def send_money(request):
  account = BankAccount.objects.get(owner=request.user)

  if request.method == 'POST':
    amount = decimal.Decimal(request.POST['amount'])
    rec_account_number = request.POST['account_number']
    rec_routing_number = request.POST['routing_number']

    # check that receiving account and routing number exist in the db
    try:
      recipient_account = BankAccount.objects.get(account_number=rec_account_number, routing_number=rec_routing_number)
    except BankAccount.DoesNotExist:
      # if they don't, return an error message
      messages.error(request, 'Invalid account or routing number')
      return redirect('send_money')

    # if they do, create a transaction in both my account and that account
    # my account should be a withdrawal and populate the note field with "Destination account number"
    my_transaction = Transaction.objects.create(
        bank_account=account,
        amount=-amount,
        note=f"Destination account number: {rec_account_number}",
        type="Withdrawal"
    )
    # the receiving account should be the opposite
    recipient_transaction = Transaction.objects.create(
        bank_account=recipient_account,
        amount=amount,
        note=f"Source account number: {account.account_number}",
        type="Deposit"
    )

    # update balances
    account.balance -= amount
    recipient_account.balance += amount
    account.save()
    recipient_account.save()

    messages.success(request, 'Money sent successfully')
    return redirect('home')

  context = {
    'account': account
  }
  return render(request, 'bank/send.html', context)


def buffer_overflow_demo(request):
    """
    Educational simulation of buffer overflow vulnerability.
    This demonstrates how exceeding buffer limits can overwrite memory.
    """
    buffer_overflow = False
    buffer_content = ""
    stack_visualization = ""
    explanation = ""
    
    if request.method == 'POST':
        username = request.POST.get('username', '')
        buffer_size = 10  # Fixed buffer size for demo
        
        if len(username) > buffer_size:
            buffer_overflow = True
            # Simulate buffer overflow: first 10 chars in buffer, rest overwrites adjacent memory
            buffer_content = username[:buffer_size]
            overflow_data = username[buffer_size:]
            
            # Create visualization
            stack_visualization = f"""
Buffer (10 bytes): [{buffer_content}]
Overflow Data: {overflow_data}
Return Address: OVERWRITTEN!
"""
            explanation = f"Buffer overflow detected! {len(overflow_data)} extra characters overflowed the {buffer_size}-byte buffer, potentially overwriting the return address and allowing code execution."
        else:
            buffer_content = username
            stack_visualization = f"""
Buffer (10 bytes): [{buffer_content}]
Return Address: SAFE
"""
            explanation = f"Input is within safe limits ({len(username)}/{buffer_size} characters)."
    
    context = {
        'buffer_overflow': buffer_overflow,
        'buffer_content': buffer_content,
        'stack_visualization': stack_visualization,
        'explanation': explanation,
    }
    return render(request, 'bank/buffer_overflow_demo.html', context)


def format_string_demo(request):
    """
    Educational simulation of format string vulnerability.
    Demonstrates how format specifiers can leak memory contents.
    """
    leaked_data = []
    explanation = ""
    
    if request.method == 'POST':
        format_string = request.POST.get('format_string', '')
        
        # Simulate format string vulnerability by interpreting common format specifiers
        if '%x' in format_string or '%p' in format_string:
            # Simulate leaking stack memory addresses
            leaked_data = [
                "0x7fff12345678",  # Fake stack address
                "0x7fff87654321",  # Another fake address
                "0xdeadbeefcafe",  # More fake data
                "0xbadc0ffee123",  # Even more fake data
            ]
            explanation = "Format specifiers like %x and %p leaked memory addresses from the stack! This could reveal sensitive information like passwords, encryption keys, or function pointers."
        
        elif '%s' in format_string:
            # Simulate leaking string data
            leaked_data = [
                "secret_password_123",  # Fake leaked string
                "admin_privileges=true",  # Fake config data
                "/etc/passwd",  # Fake file path
            ]
            explanation = "The %s specifier caused the program to interpret memory addresses as strings, leaking sensitive data from memory!"
        
        elif '%d' in format_string or '%u' in format_string:
            # Simulate leaking integer data
            leaked_data = [
                "123456789",  # Fake user ID
                "999999999",  # Fake balance
                "1337",  # Fake port number
            ]
            explanation = "Integer format specifiers leaked numeric values from memory, potentially revealing user IDs, balances, or other sensitive integers."
        
        else:
            explanation = "No dangerous format specifiers detected. Try using %x, %p, %s, %d, or %u to see memory leakage."
    
    context = {
        'leaked_data': leaked_data,
        'explanation': explanation,
    }
    return render(request, 'bank/format_string_demo.html', context)


def arp_poisoning_demo(request):
    """
    Educational simulation of ARP poisoning attack.
    Shows how attackers can intercept network traffic by spoofing ARP replies.
    """
    attack_in_progress = False
    network_diagram = ""
    attack_steps = []
    explanation = ""
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'start_attack':
            attack_in_progress = True
            network_diagram = """
[Victim Machine: 192.168.1.10] ←→ [Router: 192.168.1.1]
                    ↑
              [Attacker: 192.168.1.100]
"""
            attack_steps = [
                "1. Attacker sends fake ARP reply: 'Router is at attacker's MAC address'",
                "2. Victim updates ARP cache with spoofed MAC address",
                "3. Victim sends traffic to attacker instead of router",
                "4. Attacker forwards traffic to real router (man-in-the-middle)",
                "5. Attacker can now intercept, modify, or drop packets",
            ]
            explanation = "ARP poisoning allows attackers to become man-in-the-middle by spoofing ARP replies. This redirects victim's traffic through the attacker's machine."
        
        elif action == 'stop_attack':
            attack_in_progress = False
            network_diagram = """
[Victim Machine: 192.168.1.10] ←→ [Router: 192.168.1.1]
"""
            attack_steps = []
            explanation = "Attack stopped. Normal network communication restored."
    
    context = {
        'attack_in_progress': attack_in_progress,
        'network_diagram': network_diagram,
        'attack_steps': attack_steps,
        'explanation': explanation,
    }
    return render(request, 'bank/arp_poisoning_demo.html', context)


def port_scan(request):
    """Port scanning demo feature with threading and input validation."""
    open_ports = []
    closed_ports = []
    target = ""
    status = ""
    start_port = 1
    end_port = 1024
    timeout = 1.0

    def scan_port(host: str, port_num: int, timeout_seconds: float) -> bool:
        """Return True if the port is open."""
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout_seconds)
        try:
            return sock.connect_ex((host, port_num)) == 0
        finally:
            sock.close()

    if request.method == "POST":
        target = request.POST.get("target", "").strip()
        try:
            start_port = int(request.POST.get("start_port", "1"))
            end_port = int(request.POST.get("end_port", "1024"))
            timeout = float(request.POST.get("timeout", "1.0"))
        except ValueError:
            status = "Port range and timeout must be numeric."
            return render(request, "portscan.html", {
                "open_ports": open_ports,
                "closed_ports": closed_ports,
                "target": target,
                "status": status,
                "start_port": start_port,
                "end_port": end_port,
                "timeout": timeout,
            })

        if not target:
            status = "Please enter a valid target host or IP."
        elif start_port < 1 or end_port < 1 or start_port > 65535 or end_port > 65535 or start_port > end_port:
            status = "Port range must be between 1 and 65535 and start must be <= end."
        elif timeout <= 0:
            status = "Timeout must be positive."
        else:
            try:
                resolved_host = socket.gethostbyname(target)
                status = f"Resolved {target} → {resolved_host}. Scanning ports {start_port}-{end_port}..."

                ports = list(range(start_port, end_port + 1))
                max_workers = min(120, max(10, len(ports)))
                with ThreadPoolExecutor(max_workers=max_workers) as executor:
                    future_map = {
                        executor.submit(scan_port, resolved_host, port, timeout): port
                        for port in ports
                    }
                    for future in as_completed(future_map):
                        port_num = future_map[future]
                        try:
                            if future.result():
                                open_ports.append(port_num)
                            else:
                                closed_ports.append(port_num)
                        except Exception:
                            closed_ports.append(port_num)

                open_ports.sort()
                closed_ports.sort()
                status = f"Scan complete: {len(open_ports)} open, {len(closed_ports)} closed."
            except socket.gaierror:
                status = "Could not resolve target. Please enter a valid hostname or IP."
            except Exception as exc:
                status = f"Error during scan: {exc}" 

    return render(request, "portscan.html", {
        "open_ports": open_ports,
        "closed_ports": closed_ports,
        "target": target,
        "status": status,
        "start_port": start_port,
        "end_port": end_port,
        "timeout": timeout,
    })


def fuzz_test(request):
    """Fuzz testing page that checks user input for vulnerabilities."""
    input_text = ""
    result = ""
    if request.method == "POST":
        input_text = request.POST.get("fuzz_input", "").strip()
        if not input_text:
            result = "Input cannot be empty."
        else:
            issues = []
            lowered = input_text.lower()
            if "'" in input_text or " or " in lowered or "--" in input_text:
                issues.append("SQL injection pattern detected")
            if "%x" in input_text or "%s" in input_text or "%p" in input_text:
                issues.append("Format string pattern detected")
            if len(input_text) > 20:
                issues.append("Potential buffer overflow risk (length > 20)")
            result = ", ".join(issues) if issues else "Safe Input"
    return render(request, "bank/fuzz_testing.html", {
        "input_text": input_text,
        "result": result,
    })


def auto_fuzz(request):
    """Auto fuzzing route that generates random test cases."""
    import random
    import string

    def fuzz_classify(item: str) -> str:
        lowered = item.lower()
        if "'" in item or " or " in lowered or "--" in item:
            return "SQL injection pattern detected"
        if "%x" in item or "%s" in item or "%p" in item:
            return "Format string pattern detected"
        if len(item) > 20:
            return "Potential buffer overflow risk (length > 20)"
        return "Safe Input"

    cases = []
    for _ in range(8):
        length = random.randint(5, 25)
        candidate = ''.join(random.choice(string.ascii_letters + string.digits + "'% --xps") for _ in range(length))
        cases.append((candidate, fuzz_classify(candidate)))

    return render(request, "bank/fuzz_testing.html", {
        "auto": True,
        "cases": cases,
    })

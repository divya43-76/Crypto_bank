from django.shortcuts import redirect, render
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .forms import UserRegisterForm
from bank.models import BankAccount
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from django.contrib.auth.hashers import make_password
from django.db import connection
import hashlib
import bcrypt
from datetime import datetime
import sqlite3


def custom_register(request):
    if request.method == 'POST':
      username = request.POST['username']
      password = request.POST['password']

      # make sure a user does not already exist
      with connection.cursor() as cursor:
        cursor.execute(f"SELECT * FROM auth_user WHERE username='{username}'")
        user_row = cursor.fetchone()
        if user_row:
          error = 'Username already exists. Please choose a different one.'
          return render(request, 'users/register.html', {'error': error})
      
      # Hash the password using SHA256 (insecure) for the vulnerable demo.
      # This is intentionally insecure and matches the behavior of the SQL injection demo.
      hashed_password = vulnerable_hasher(password)

      current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
      
      # Execute raw sql
      with connection.cursor() as cursor:
        cursor.execute(
            "INSERT INTO auth_user (username, email, password, is_superuser, first_name, last_name, is_staff, is_active, date_joined) VALUES (%s, '', %s, 0, '', '', 0, 1, %s)",
            [username, hashed_password, current_time]
        )

      # Get the newly created user from the database
      query = f"SELECT * FROM auth_user WHERE username='{username}'"

      with connection.cursor() as cursor:
          cursor.execute(query)
          user_row = cursor.fetchone()
      
      # Log in the user and create a new bank account
      if user_row is not None:
        user_id = user_row[0]
        user_obj = User.objects.get(pk=user_id)
        BankAccount.objects.create(owner=user_obj)
        messages.success(request, f'Account created for {username}! You are now able to log in.')
        return redirect('login')
      
      # If the user wasn't created successfully, show an error message
      else:
        error = 'Error creating user. Please try again.'
    
    else:
      error = None

    return render(request, 'users/register.html', {'error': error})


def secure_register(request):
    """Secure registration using bcrypt hashing.

    This registration endpoint stores passwords using bcrypt, allowing the secure login
    to verify using bcrypt.checkpw.
    """
    if request.method == 'POST':
      username = request.POST['username']
      password = request.POST['password']

      # make sure a user does not already exist
      with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM auth_user WHERE username = %s", [username])
        user_row = cursor.fetchone()
        if user_row:
          error = 'Username already exists. Please choose a different one.'
          return render(request, 'users/secure_register.html', {'error': error})

      # Hash the password using bcrypt for secure storage
      hashed_password = my_hasher(password)

      current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

      with connection.cursor() as cursor:
        cursor.execute(
            "INSERT INTO auth_user (username, email, password, is_superuser, first_name, last_name, is_staff, is_active, date_joined) VALUES (%s, '', %s, 0, '', '', 0, 1, %s)",
            [username, hashed_password, current_time]
        )

      # Get the newly created user from the database
      with connection.cursor() as cursor:
          cursor.execute("SELECT * FROM auth_user WHERE username = %s", [username])
          user_row = cursor.fetchone()

      if user_row is not None:
        user_id = user_row[0]
        user_obj = User.objects.get(pk=user_id)
        BankAccount.objects.create(owner=user_obj)
        messages.success(request, f'Account created for {username}! You are now able to log in.')
        return redirect('secure_login')

      error = 'Error creating user. Please try again.'
    else:
      error = None

    return render(request, 'users/secure_register.html', {'error': error})


def custom_login(request):
    # instead of letting Django handle login, we do it ourself using 
    # raw sql queries in order to introduce the sql injection bug

    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        # username += "	' or '1'='1"
        print(username, password)

        hashed_password = vulnerable_hasher(password)

        # Raw SQL query. Here is the SQL injection vulnerability
        query = f"""
          SELECT * FROM auth_user WHERE username='{username}' AND password='{hashed_password}'
        """

        print("This is the query that may contain SQL injection")
        print(query)
        
        # Execute the query using Django's database connection
        con = sqlite3.connect('db.sqlite3')
        con.executescript(query)
        
        q = f"SELECT * FROM auth_user WHERE username='{username}' AND password='{hashed_password}'"
        with connection.cursor() as cursor:
          cursor.execute(q)
          user_row = cursor.fetchone()

        # if the query returned a row then the user is there and we can authenticate them
        if user_row is not None:
          user_id = user_row[0]
          user = User.objects.get(pk=user_id) #User.objects.filter(pk=user_id)[0]
          if user is not None:
            login(request, user)
            return redirect('bank_dashboard')
        
        # If the query didn't return a user row, show an error message
        error = 'Invalid username or password'
        sql_query = query.strip()
    
    else:
        error = None
        sql_query = None
    
    # Render the login template with the error message (if any) and the SQL query
    return render(request, 'users/login.html', {'error': error, 'sql_query': sql_query})


def my_hasher(password):
    """
    Hash password using bcrypt for secure storage.
    bcrypt automatically generates a salt and includes it in the hash.
    This is much more secure than simple SHA256 hashing.
    """
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


def vulnerable_hasher(password):
    """
    Vulnerable password hashing using SHA256 (no salt).
    This is intentionally insecure for the SQL injection demo.
    Direct string comparison with stored hash will fail because:
    - No salt means rainbow table attacks are possible
    - SHA256 is fast, allowing brute force attacks
    - Same password always produces same hash
    """
    return hashlib.sha256(password.encode('utf-8')).hexdigest()


def secure_login(request):
    """
    Secure login implementation using bcrypt for password verification.

    This demonstrates proper password checking with secure hashing.

    Notes:
      - bcrypt is used because it is slow and includes a salt, which defends against brute-force and rainbow table attacks.
      - Direct password comparison (e.g., comparing plain-text passwords to stored strings) is insecure because it requires storing passwords in a reversible or predictable form.
      - bcrypt.checkpw takes the plain password and a stored bcrypt hash (which embeds the salt) and performs a safe comparison.
    """
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        
        # Retrieve user and hashed password from database
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT id, username, password FROM auth_user WHERE username = %s AND is_active = 1",
                [username]
            )
            user_row = cursor.fetchone()
        
        if user_row:
            user_id, db_username, stored_hash = user_row
            user = User.objects.get(pk=user_id)

            login_success = False

            # Primary check: validate against bcrypt hash stored in the database.
            # bcrypt hashes include a salt, so the same password will produce a different hash each time.
            # bcrypt.checkpw safely compares the plaintext password to the stored hash.
            try:
                if bcrypt.checkpw(password.encode('utf-8'), stored_hash.encode('utf-8')):
                    login_success = True
            except ValueError:
                # The stored password is not a valid bcrypt hash (legacy account or corruption).
                # We will handle legacy passwords below.
                login_success = False

            # Legacy support: some older accounts may have passwords stored using a different scheme.
            # For these accounts we allow one successful login via direct comparison and then upgrade the
            # stored password to bcrypt to make it secure moving forward.
            if not login_success:
                # The direct comparison is insecure, but allows existing users to keep using their accounts.
                # We support both plain-text and the old SHA256-based hashing used by the vulnerable demo.
                if stored_hash == password or stored_hash == vulnerable_hasher(password):
                    login_success = True

                    # Upgrade the stored password to bcrypt so the next login uses secure verification.
                    user.password = my_hasher(password)
                    user.save(update_fields=['password'])

            if login_success:
                login(request, user)  # Django sets the session on successful authentication
                messages.success(request, f'Welcome back, {username}!')
                return redirect('bank_dashboard')

            # Password did not match any supported scheme
            error = 'Invalid username or password'
        else:
            # Username does not exist
            error = 'Invalid username or password'
        
        # Check for SQL injection attempts (for educational display purposes)
        attack_message = None
        if "'" in username or "OR" in username.upper() or "AND" in username.upper() or "--" in username:
            attack_message = "SQL injection attempt detected and blocked! The secure login uses parameterized queries that prevent malicious SQL code execution."
    
    else:
        error = None
        attack_message = None
    
    return render(request, 'users/secure_login.html', {
        'error': error, 
        'attack_message': attack_message
    })


# @login_required
# def profile(request):
#   return render(request, 'users/profile.html')


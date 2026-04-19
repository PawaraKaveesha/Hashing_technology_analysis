#!/usr/bin/env python3
"""
================================================================================
UNILEARN AUTHENTICATION SUBSYSTEM - PROTOTYPE
================================================================================

Title           : UniLearn LMS Authentication System
Group Members   : [To be filled by group]
Date            : April 2026
Coursework      : PUSL2025 - Track B Prototype

Description:
    This prototype demonstrates secure password storage and verification for
    the UniLearn Learning Management System. It implements SHA-1, SHA-256, and
    SHA-3-256 hashing algorithms with per-user salting using Python's standard
    library (hashlib, secrets, sqlite3).

Security Notes:
    - Uses constant-time comparison (hmac.compare_digest) to prevent timing attacks
    - Each user has a unique random salt generated using cryptographic-secure
      random number generator (secrets module)
    - Passwords are never stored in plaintext
    - Database stores: username, salt (hex), hashed_password (hex), algorithm,
      and creation timestamp

Author: Security Development Team
Institution: University Project - PUSL2025 Coursework
================================================================================
"""

# ==============================================================================
# STANDARD LIBRARY IMPORTS
# ==============================================================================
import hashlib          # Cryptographic hash functions (SHA-1, SHA-256, SHA-3-256)
import secrets        # Cryptographically secure random number generation
import sqlite3        # SQLite database for user storage
import datetime      # Timestamp handling
import getpass        # Secure password input (no echo)
import hmac          # Constant-time comparison for security
import time          # Benchmarking
import os            # Operating system interface (clear screen)
import sys           # System exit

# ==============================================================================
# CONSTANTS AND CONFIGURATION
# ==============================================================================
DATABASE_FILE = "unilearn_auth.db"
SALT_LENGTH = 16          # 16 bytes = 128 bits (recommended minimum)
HASH_ITERATIONS = 1       # Single iteration for this prototype
                            # NOTE: In production, use 100,000+ iterations
                            # or memory-hard functions like Argon2

# Supported hash algorithms with their display names and functions
ALGORITHMS = {
    "1": ("SHA-1", "sha1"),
    "2": ("SHA-256", "sha256"),
    "3": ("SHA-3-256", "sha3_256")
}


# ==============================================================================
# DATABASE MANAGEMENT
# ==============================================================================

def init_database():
    """
    Initialize the SQLite database with the users table.
    
    Security Decision:
        - Uses单独的 users table for clean separation
        - Stores salt and hash as hex strings for compatibility
        - Created_at timestamp for audit purposes
    """
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()
    
    # Create users table if it doesn't exist
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            salt TEXT NOT NULL,
            hashed_password TEXT NOT NULL,
            algorithm TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    
    conn.commit()
    conn.close()
    print(f"[+] Database initialized: {DATABASE_FILE}")


def database_exists():
    """Check if database file exists."""
    return os.path.exists(DATABASE_FILE)


# ==============================================================================
# CRYPTOGRAPHIC FUNCTIONS
# ==============================================================================

def generate_salt(length: int = SALT_LENGTH) -> str:
    """
    Generate a cryptographically secure random salt.
    
    Security Decision:
        - Uses secrets.token_bytes() for cryptographic security
        - Returns hex string for easy storage in database
        - 16 bytes (128 bits) is the recommended minimum salt length
        
    Args:
        length: Number of random bytes to generate
        
    Returns:
        Hex string representation of the salt
    """
    return secrets.token_hex(length)


def compute_hash(password: str, salt: str, algorithm: str) -> str:
    """
    Compute the hash of password + salt using the specified algorithm.
    
    Security Decision:
        - Concatenates password with salt before hashing
        - This prevents rainbow table attacks
        - Each user has unique salt, so identical passwords produce different hashes
        
    Args:
        password: The user's plaintext password
        salt: The unique salt for this user (hex string)
        algorithm: The hash algorithm name ('sha1', 'sha256', 'sha3_256')
        
    Returns:
        Hex string representation of the hash
    """
    # Convert hex salt back to bytes for concatenation
    salt_bytes = bytes.fromhex(salt)
    
    # Combine password (as bytes) with salt
    combined = password.encode('utf-8') + salt_bytes
    
    # Select and apply the hash algorithm
    if algorithm == "sha1":
        hash_obj = hashlib.sha1(combined)
    elif algorithm == "sha256":
        hash_obj = hashlib.sha256(combined)
    elif algorithm == "sha3_256":
        hash_obj = hashlib.sha3_256(combined)
    else:
        raise ValueError(f"Unsupported algorithm: {algorithm}")
    
    return hash_obj.hexdigest()


def constant_time_compare(a: str, b: str) -> bool:
    """
    Compare two strings in constant time to prevent timing attacks.
    
    Security Decision:
        - Timing attacks can reveal password hashes by measuring how long
          the comparison takes (attackers compare partially matched chars)
        - hmac.compare_digest() takes the same time regardless of where
          the difference is found, defeating this attack vector
        
    Args:
        a: First string to compare
        b: Second string to compare
        
    Returns:
        True if strings are equal, False otherwise
    """
    return hmac.compare_digest(a, b)


# ==============================================================================
# USER MANAGEMENT FUNCTIONS
# ==============================================================================

def register_user(username: str, password: str, algorithm_key: str) -> tuple:
    """
    Register a new user with the specified password and algorithm.
    
    Args:
        username: The desired username
        password: The plaintext password
        algorithm_key: The algorithm selection ('1', '2', or '3')
        
    Returns:
        Tuple of (success: bool, message: str)
    """
    # Input validation
    if not username or not password:
        return False, "Username and password cannot be empty."
    
    if len(password) < 4:
        return False, "Password must be at least 4 characters."
    
    if algorithm_key not in ALGORITHMS:
        return False, "Invalid algorithm selection."
    
    # Check if user already exists
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()
    
    cursor.execute("SELECT username FROM users WHERE username = ?", (username,))
    if cursor.fetchone():
        conn.close()
        return False, f"User '{username}' already exists."
    
    try:
        # Generate salt and compute hash
        algorithm_name, algorithm_id = ALGORITHMS[algorithm_key]
        salt = generate_salt()
        hashed_password = compute_hash(password, salt, algorithm_id)
        
        # Store user in database
        created_at = datetime.datetime.now().isoformat()
        
        cursor.execute("""
            INSERT INTO users (username, salt, hashed_password, algorithm, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (username, salt, hashed_password, algorithm_name, created_at))
        
        conn.commit()
        conn.close()
        
        # Security note based on algorithm
        security_note = get_security_note(algorithm_name)
        print(f"\n{security_note}")
        
        return True, f"User '{username}' registered successfully with {algorithm_name}."
        
    except Exception as e:
        conn.close()
        return False, f"Registration failed: {str(e)}"


def authenticate_user(username: str, password: str) -> tuple:
    """
    Authenticate a user by verifying their password.
    
    Args:
        username: The username to authenticate
        password: The plaintext password to verify
        
    Returns:
        Tuple of (success: bool, message: str, algorithm: str)
    """
    if not username or not password:
        return False, "Username and password cannot be empty.", ""
    
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()
    
    # Retrieve user data
    cursor.execute("""
        SELECT username, salt, hashed_password, algorithm 
        FROM users 
        WHERE username = ?
    """, (username,))
    
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        # Security: Don't reveal if user exists (prevents enumeration)
        return False, "Invalid username or password.", ""
    
    stored_username, salt, stored_hash, algorithm = row
    
    # Recompute hash with stored salt and algorithm
    algorithm_id = get_algorithm_id(algorithm)
    computed_hash = compute_hash(password, salt, algorithm_id)
    
    # Constant-time comparison
    if constant_time_compare(computed_hash, stored_hash):
        return True, f"Login successful for '{username}'.", algorithm
    else:
        return False, "Invalid username or password.", ""


def get_algorithm_id(algorithm_name: str) -> str:
    """Convert algorithm display name to hashlib identifier."""
    for key, (name, aid) in ALGORITHMS.items():
        if name == algorithm_name:
            return aid
    return "sha256"  # Default


# ==============================================================================
# ADMIN FUNCTIONS
# ==============================================================================

def admin_view_users():
    """
    Display all registered users (admin view).
    
    Security Note:
        - Shows algorithm and hash length, but NOT the actual hash
        - This demonstrates the stored data without compromising security
    """
    if not database_exists():
        print("[-] No users registered yet.")
        return
    
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT username, algorithm, hashed_password, created_at 
        FROM users 
        ORDER BY username
    """)
    
    rows = cursor.fetchall()
    conn.close()
    
    if not rows:
        print("[-] No users in database.")
        return
    
    print("\n" + "=" * 70)
    print("ADMIN VIEW - REGISTERED USERS")
    print("=" * 70)
    print(f"{'Username':<20} {'Algorithm':<12} {'Hash Length':<12} {'Created At'}")
    print("-" * 70)
    
    for username, algorithm, hashed_password, created_at in rows:
        hash_length = len(hashed_password)
        # Show only first 8 characters for reference (not full hash)
        hash_preview = hashed_password[:8] + "..."
        print(f"{username:<20} {algorithm:<12} {hash_length:<12} {created_at[:10]}")
    
    print("-" * 70)
    print(f"Total users: {len(rows)}")
    print("=" * 70)


def get_security_note(algorithm: str) -> str:
    """Return a security explanation note based on the algorithm used."""
    notes = {
        "SHA-1": """
[SECURITY NOTE] SHA-1 is included for legacy compatibility only.
WARNING: SHA-1 is considered cryptographically BROKEN due to collision
attacks. DO NOT use for new systems. Only provided here for comparison.
In production, use SHA-256 or SHA-3-256.
        """,
        "SHA-256": """
[SECURITY NOTE] SHA-256 (SHA-2 family) is currently recommended by NIST.
- 256-bit output provides strong collision resistance
- Widely used in modern applications (SSL certificates, Bitcoin, etc.)
- Suitable for medium-security applications
- Consider using key stretching (multiple iterations) for passwords
        """,
        "SHA-3-256": """
[SECURITY NOTE] SHA-3-256 (Keccak) is the latest NIST standard.
- Based on completely different cryptographic construction (sponge)
- resistant to known attacks on SHA-2 family
- Recommended for highest security requirements
- This is the PREFERRED algorithm for new implementations
        """
    }
    return notes.get(algorithm, "")


# ==============================================================================
# DEMONSTRATION AND BENCHMARKING
# ==============================================================================

def register_demo_users():
    """
    Register 5 sample users with different algorithms for demonstration.
    
    This allows immediate testing of all three hash algorithms.
    """
    demo_users = [
        ("alice_smith", "password123", "1"),    # SHA-1
        ("bob_jones", "securePass456", "2"),  # SHA-256
        ("charlie_dev", "charlie2024!", "3"), # SHA-3-256
        ("diana_kumar", "diana!@#$%", "2"),   # SHA-256
        ("eve_wilson", "eve123456", "3")      # SHA-3-256
    ]
    
    print("\n[+] Registering demo users...")
    
    for username, password, algo_key in demo_users:
        success, message = register_user(username, password, algo_key)
        if success:
            print(f"    [+] {message}")
        else:
            print(f"    [-] {message}")
    
    print("\n[+] Demo users registered successfully!")
    print("[*] Run Admin View to see all users.")


def benchmark_algorithms():
    """
    Benchmark all three hash algorithms with 1000 iterations each.
    
    This measures processing time to help with experimental results.
    
    Security Note:
        - Lower time is better for user experience
        - But shorter time with weak algorithm is NOT a security benefit
        - Balanced choice considers both security AND performance
    """
    test_password = "benchmarkTest123"
    test_salt = generate_salt()
    
    print("\n" + "=" * 70)
    print("BENCHMARK - HASHING ALGORITHMS COMPARISON")
    print("=" * 70)
    print("Running 1000 iterations for each algorithm...\n")
    
    algorithms_to_test = [
        ("SHA-1", "sha1"),
        ("SHA-256", "sha256"),
        ("SHA-3-256", "sha3_256")
    ]
    
    results = []
    
    for name, algo_id in algorithms_to_test:
        # Warm-up (avoid cold-start timing)
        for _ in range(10):
            compute_hash(test_password, test_salt, algo_id)
        
        # Actual benchmark
        start_time = time.perf_counter()
        
        for _ in range(1000):
            compute_hash(test_password, test_salt, algo_id)
        
        end_time = time.perf_counter()
        elapsed = (end_time - start_time) * 1000  # Convert to milliseconds
        avg_time = elapsed / 1000  # Per iteration
        
        results.append((name, avg_time))
        
        print(f"    {name:<12}: {avg_time:.4f} ms per hash ({elapsed:.2f} ms total)")
    
    print("\n" + "-" * 70)
    print("ANALYSIS:")
    
    # Sort by time
    results.sort(key=lambda x: x[1])
    
    fastest = results[0]
    print(f"    Fastest: {fastest[0]} at {fastest[1]:.4f} ms/hash")
    
    # Security recommendations
    print("\n" + "-" * 70)
    print("SECURITY RECOMMENDATIONS:")
    print("""
    1. SHA-1: DEPRECATED - Only provided for legacy comparison
       - Has known collision vulnerabilities
       - DO NOT use for new authentication systems
       
    2. SHA-256: RECOMMENDED for current use
       - Part of SHA-2 family, widely adopted
       - Good balance of security and performance
       
    3. SHA-3-256: PREFERRED for highest security
       - Latest NIST standard (2015)
       - Different construction from SHA-2
       - Best long-term security outlook
    """)
    print("=" * 70)


# ==============================================================================
# USER INTERFACE
# ==============================================================================

def clear_screen():
    """Clear the terminal screen."""
    os.system('cls' if os.name == 'nt' else 'clear')


def print_header():
    """Print the application header."""
    print("""
================================================================================
               UNILEARN AUTHENTICATION SUBSYSTEM
                   PUSL2025 - Track B Prototype
================================================================================
    Secure Password Storage: SHA-1, SHA-256, SHA-3-256
    Database: SQLite (unilearn_auth.db)
================================================================================
    """)


def print_menu():
    """Print the main menu options."""
    print("""
MAIN MENU:
---------
1. Register New User
2. Login (Authenticate)
3. Admin View - List Users
4. Benchmark - Compare Algorithms
5. Register Demo Users (5 samples)
6. View Security Information
0. Exit

Enter choice: """, end="")


def get_password_input(prompt: str = "Enter password: ") -> str:
    """
    Get password input with hidden characters.
    
    Security Decision:
        - Uses getpass for secure input (no echo on terminal)
        - This prevents shoulder surfing attacks
    """
    return getpass.getpass(prompt)


def main():
    """
    Main CLI loop for the UniLearn Authentication System.
    
    This provides a complete menu-driven interface for:
    - User registration with algorithm selection
    - User authentication with verification
    - Admin functions
    - Benchmarking
    - Demo mode
    """
    # Initialize database on startup
    init_database()
    
    clear_screen()
    print_header()
    
    while True:
        try:
            print_menu()
            choice = input().strip()
            
            print()  # Empty line for formatting
            
            if choice == "1":
                # Register new user
                print("=== USER REGISTRATION ===")
                username = input("Enter username: ").strip()
                
                if not username:
                    print("[-] Username cannot be empty.")
                    continue
                
                print("\nSelect Hash Algorithm:")
                print("  1. SHA-1   (DEPRECATED - for comparison only)")
                print("  2. SHA-256 (RECOMMENDED)")
                print("  3. SHA-3-256 (PREFERRED - highest security)")
                algo_choice = input("Enter choice (1-3): ").strip()
                
                if algo_choice not in ["1", "2", "3"]:
                    print("[-] Invalid algorithm selection.")
                    continue
                
                password = get_password_input("Enter password: ")
                confirm = get_password_input("Confirm password: ")
                
                if password != confirm:
                    print("[-] Passwords do not match.")
                    continue
                
                if len(password) < 4:
                    print("[-] Password must be at least 4 characters.")
                    continue
                
                success, message = register_user(username, password, algo_choice)
                print(f"\n{'[+]' if success else '[-]'} {message}")
                
                if success:
                    print(f"\n[SECURITY TIP] Algorithm used: {ALGORITHMS[algo_choice][0]}")
                    print(get_security_note(ALGORITHMS[algo_choice][0]))
            
            elif choice == "2":
                # Login
                print("=== USER LOGIN ===")
                username = input("Enter username: ").strip()
                password = get_password_input("Enter password: ")
                
                success, message, algorithm = authenticate_user(username, password)
                
                if success:
                    print(f"\n[+] SUCCESS: {message}")
                    print(f"[*] Algorithm used: {algorithm}")
                    print(get_security_note(algorithm))
                else:
                    print(f"\n[-] FAILED: {message}")
                    print("[*] Note: Login failed. Using correct algorithm won't help")
                    print("     if your password is wrong (no information leak).")
            
            elif choice == "3":
                # Admin view
                admin_view_users()
            
            elif choice == "4":
                # Benchmark
                benchmark_algorithms()
            
            elif choice == "5":
                # Demo users
                print("=== REGISTER DEMO USERS ===")
                print("This will register 5 sample users with different algorithms.")
                confirm = input("Continue? (y/n): ").strip().lower()
                
                if confirm == "y":
                    register_demo_users()
                else:
                    print("[-] Cancelled.")
            
            elif choice == "6":
                # Security information
                print("""
================================================================================
                    SECURITY INFORMATION
================================================================================

WHY HASHING MATTERS:
-----------------
When storing passwords, you should NEVER store them in plaintext. If your database
is compromised, all user passwords are exposed. Instead, we store a one-way hash:

    plaintext_password + salt --> hash_function --> stored_hash

The salt is unique per user and prevents these attacks:
    - Rainbow table attacks (precomputed hash lookup)
    - Mass password leakage (users with same password have different hashes)

ALGORITHMS EXPLAINED:
-------------------
1. SHA-1: OLD, BROKEN - Do not use
   - Deprecated due to collision attacks (2005)
   - Included only for comparison
   
2. SHA-256: CURRENT STANDARD
   - Part of SHA-2 family (SHA-224, SHA-256, SHA-384, SHA-512)
   - Recommended by NIST for current use
   - 256-bit output, very strong
   
3. SHA-3-256: NEXT GENERATION (2015)
   - Based on Keccak algorithm
   - Different mathematical construction (sponge function)
   - Future-proof, recommended for new systems

IMPORTANT SECURITY PRACTICES:
--------------------------
1. Use unique salts per user
2. Use constant-time comparison (prevents timing attacks)
3. Consider key stretching (multiple iterations)
4. In production: Use Argon2 or bcrypt (memory-hard functions)
5. NEVER store plaintext passwords
================================================================================
                """)
            
            elif choice == "0":
                # Exit
                print("[+] Thank you for using UniLearn Authentication System.")
                print("[+] Exiting...")
                break
            
            else:
                print("[-] Invalid choice. Please enter 0-6.")
            
            # Pause before next iteration
            print()
            input("Press Enter to continue...")
            clear_screen()
            
        except KeyboardInterrupt:
            print("\n\n[!] Interrupted. Exiting...")
            break
        except Exception as e:
            print(f"\n[-] Error: {str(e)}")
            print("[-] Please try again.")


# ==============================================================================
# ENTRY POINT
# ==============================================================================

if __name__ == "__main__":
    main()
import subprocess

def reset():
    print("WARNING: This will wipe all Registry Data (Certificates, Devices, Accounts, Audit Logs).")
    print("NOTE: The admin@map.go credentials are NOT stored in the database — they will be kept safe.")
    confirm = input("Are you sure? (y/N): ")
    if confirm.lower() != 'y':
        print("Abort.")
        return

    # Run each table truncation individually to avoid one failure stopping the rest.
    # The tables are correct as of the current schema (audit_log is singular).
    tables = [
        "certificate_transfers",
        "transfer_messages",
        "certificates",
        "production_devices",
        "account_holders",
        "audit_log",
    ]

    all_ok = True
    for table in tables:
        try:
            cmd = [
                "docker", "exec", "eecs-postgres",
                "psql", "-U", "eecs_admin", "-d", "eecs_db",
                "-c", f"TRUNCATE {table} CASCADE;"
            ]
            result = subprocess.run(cmd, check=True, capture_output=True, text=True)
            print(f"  ✓ Cleared {table}")
        except subprocess.CalledProcessError as e:
            print(f"  ✗ Failed to clear {table}: {e.stderr.strip()}")
            all_ok = False

    if all_ok:
        print("\n[SUCCESS] Registry has been reset to block zero.")
        print("[SAFE]    admin@map.go credentials are hardcoded in the frontend — unaffected by reset.")
    else:
        print("\n[WARNING] Some tables could not be cleared. Check the errors above.")

if __name__ == "__main__":
    reset()

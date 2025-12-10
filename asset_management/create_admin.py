from auth import create_user

if __name__ == "__main__":
    # You can change these values if you like
    create_user("Admin", "User", "admin@example.com", "Admin123!", is_it_staff=True)
    print("Admin user created.")

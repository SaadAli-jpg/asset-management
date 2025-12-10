from auth import create_user

if __name__ == "__main__":
    # Create a regular user (is_it_staff=False)
    create_user("John", "Doe", "user@example.com", "User123!", is_it_staff=False)
    print("Regular user created.")

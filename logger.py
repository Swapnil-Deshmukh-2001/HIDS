import logging

# Create a logger
logger = logging.getLogger('auth_logger')
logger.setLevel(logging.INFO)

# Create a file handler
file_handler = logging.FileHandler('logs\auth.log')
file_handler.setLevel(logging.INFO)

# Create a console handler
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)

# Create a formatter and attach it to the handlers
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
file_handler.setFormatter(formatter)
console_handler.setFormatter(formatter)

# Add the handlers to the logger
logger.addHandler(file_handler)
logger.addHandler(console_handler)

# Rest of the script remains the same
import os
import time

while True:
    # Get the current time
    current_time = time.strftime("%Y-%m-%d %H:%M:%S")

    # Log a message
    logger.info(f"System log entry at {current_time}")
    print(f"Logged message at {current_time}")  # Add this print statement

    # Simulate some system activity
    logger.info(f"User {os.getlogin()} logged in")
    print(f"Logged user login at {current_time}")  # Add this print statement

    # Wait for 5 seconds before logging again
    time.sleep(5)
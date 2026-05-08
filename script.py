from time import sleep
import os

import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager


MESSAGE_FILE = "msg.txt"


def load_message() -> str:
    if not os.path.exists(MESSAGE_FILE):
        print(f"Error: '{MESSAGE_FILE}' not found.")
        print(f"Create '{MESSAGE_FILE}' and add your message first.")
        raise SystemExit(1)

    with open(MESSAGE_FILE, "r", encoding="utf-8") as file:
        message = file.read().strip()

    if not message:
        print(f"Error: '{MESSAGE_FILE}' is empty. Add a message and run again.")
        raise SystemExit(1)

    return message


def normalize_phone(phone_value) -> str:
    phone = str(phone_value).strip()
    if phone.endswith(".0"):
        phone = phone[:-2]
    return "".join(ch for ch in phone if ch.isdigit() or ch == "+")


def print_number_list(records: list[dict]) -> None:
    print("\nNumbers loaded from Excel:")
    print("-" * 44)
    print(f"{'S.No':<6}{'Excel Row':<12}{'Phone'}")
    print("-" * 44)
    for serial_no, item in enumerate(records, start=1):
        print(f"{serial_no:<6}{item['excel_row']:<12}{item['phone']}")
    print("-" * 44)


def select_numbers(records: list[dict]) -> list[dict]:
    valid_rows = {item["excel_row"] for item in records}

    while True:
        choice = (
            input(
                "\nSend to all / range / specific rows? (all/range/specific): "
            )
            .strip()
            .lower()
        )

        if choice == "all":
            return records

        if choice == "range":
            raw_start = input("Enter start Excel row number: ").strip()
            raw_end = input("Enter end Excel row number: ").strip()
            if not (raw_start.isdigit() and raw_end.isdigit()):
                print("Invalid input. Please enter numeric row numbers.")
                continue

            start_row = int(raw_start)
            end_row = int(raw_end)
            if start_row > end_row:
                start_row, end_row = end_row, start_row

            selected = [
                item for item in records if start_row <= item["excel_row"] <= end_row
            ]
            if not selected:
                print("No valid numbers found in that row range.")
                continue
            return selected

        if choice == "specific":
            raw_rows = input(
                "Enter Excel row numbers (comma separated, example: 2,5,9): "
            ).strip()
            try:
                row_numbers = sorted(
                    {
                        int(value.strip())
                        for value in raw_rows.split(",")
                        if value.strip()
                    }
                )
            except ValueError:
                print("Invalid input. Please enter only numeric row numbers.")
                continue

            if not row_numbers:
                print("Please enter at least one row number.")
                continue

            invalid_rows = [row for row in row_numbers if row not in valid_rows]
            if invalid_rows:
                print(
                    "These row numbers are not available in loaded data: "
                    + ", ".join(str(row) for row in invalid_rows)
                )
                continue

            selected = [item for item in records if item["excel_row"] in row_numbers]
            return selected

        print("Invalid option. Type all, range, or specific.")


def load_phone_numbers() -> list[dict]:
    excel_path = input("Enter Excel file path: ").strip().strip('"')
    if not excel_path:
        print("Error: Excel path cannot be empty.")
        raise SystemExit(1)

    if not os.path.exists(excel_path):
        print(f"Error: Excel file not found: {excel_path}")
        raise SystemExit(1)

    try:
        data = pd.read_excel(excel_path)
    except Exception as exc:
        print(f"Error reading Excel file: {exc}")
        raise SystemExit(1)

    columns_lower = {str(col).strip().lower(): col for col in data.columns}
    if "phone" not in columns_lower:
        print("Error: 'phone' column not found in the Excel file.")
        raise SystemExit(1)

    phone_column = columns_lower["phone"]
    records = []
    for index, value in data[phone_column].items():
        if pd.isna(value):
            continue
        phone = normalize_phone(value)
        if not phone:
            continue
        records.append({"excel_row": int(index) + 2, "phone": phone})

    records = sorted(records, key=lambda item: item["excel_row"])

    if not records:
        print("Error: No valid phone numbers found in 'phone' column.")
        raise SystemExit(1)

    return records


def send_messages(records: list[dict], message: str) -> None:
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
    driver.maximize_window()

    try:
        print("Opening WhatsApp Web...")
        driver.get("https://web.whatsapp.com")
        input("Press ENTER after you log in and chats are visible...")

        total = len(records)
        for idx, item in enumerate(records, start=1):
            phone = item["phone"]
            excel_row = item["excel_row"]
            print(f"[{idx}/{total}] Sending to {phone} (Excel row {excel_row})")
            try:
                driver.get(f"https://web.whatsapp.com/send?phone={phone}&text=")
                box = WebDriverWait(driver, 20).until(
                    EC.presence_of_element_located(
                        (By.XPATH, "//div[@contenteditable='true'][@data-tab='10']")
                    )
                )
                box.click()

                for line_index, line in enumerate(message.splitlines()):
                    if line_index > 0:
                        box.send_keys(Keys.SHIFT, Keys.ENTER)
                    box.send_keys(line)

                box.send_keys(Keys.ENTER)
                print("  Sent.")
                sleep(2)
            except Exception as exc:
                print(f"  Failed: {exc}")
                continue

        print("Done sending messages.")
    finally:
        driver.quit()


def main() -> None:
    message = load_message()
    records = load_phone_numbers()
    print(f"Loaded {len(records)} phone number(s) from Excel.")
    print_number_list(records)
    selected_records = select_numbers(records)
    print(f"Selected {len(selected_records)} phone number(s) to send.")
    send_messages(selected_records, message)


if __name__ == "__main__":
    main()
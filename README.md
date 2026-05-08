# WhatsApp Bulk Message Automation

This script sends a message to multiple WhatsApp numbers using data from an Excel file.

## What This Script Does

- Reads your message from `msg.txt`
- Reads phone numbers from an Excel file
- Shows all numbers with:
  - serial number (`S.No`)
  - Excel row number (`Excel Row`)
  - phone number
- Lets you choose who to send:
  - all rows
  - a row range
  - specific row numbers
- Opens WhatsApp Web and sends the message one by one

## Requirements

- Python 3.9+
- Google Chrome installed
- Internet connection
- WhatsApp account (login via QR in WhatsApp Web)

Install packages:

```bash
pip install pandas selenium webdriver-manager openpyxl
```

## Required Files

Keep these files in the same folder:

- `script.py`
- `msg.txt` (your message text)
- your Excel file (example: `contacts.xlsx`)

## Excel Format (Important)

Your Excel file **must** contain a column named:

- `phone`

Example:

| name | phone        |
|------|--------------|
| Ram  | 919876543210 |
| Sam  | +919812345678 |

Notes:

- Column name should be exactly `phone` (case-insensitive is supported, but keep it simple and use `phone`).
- Empty phone rows are skipped.
- Invalid/blank numbers after cleanup are skipped.

## Message File Format

Create `msg.txt` and type your message.

Multi-line messages are supported.

Example `msg.txt`:

```text
Hello,
This is a test bulk message.
Thank you.
```

## How To Start

From this folder, run:

```bash
python script.py
```

Then follow prompts:

1. Enter Excel file path (for example: `D:\whatsapp-bulk-messages\send_msg_automation\contacts.xlsx`)
2. Script loads numbers and displays list with `S.No`, `Excel Row`, and `Phone`
3. Choose send mode:
   - `all`
   - `range` (start row + end row)
   - `specific` (comma-separated row numbers, example `2,5,9`)
4. Browser opens WhatsApp Web
5. Scan QR and log in
6. Press Enter in terminal
7. Script sends messages to selected rows

## Row Number Behavior

- `Excel Row` shown by script matches the actual row in your Excel sheet.
- Selection in `range` and `specific` mode uses these same Excel row numbers.
- Numbers are processed in sorted Excel row order.

## Common Issues

- **`msg.txt not found`**: create `msg.txt` in same folder.
- **`msg.txt is empty`**: add some message text.
- **`phone column not found`**: rename the Excel column to `phone`.
- **Excel file not found**: provide full correct file path.
- **Not sending to some contacts**: check if phone format is valid and WhatsApp exists for that number.

## Safety Tips

- Test with 1-2 numbers first.
- Keep a delay between messages (already included in script).
- Avoid sending spam or violating WhatsApp policy.

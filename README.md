# SafeVault Secure Application

## Overview

SafeVault is a demo web app built to demonstrate secure coding using Microsoft Copilot.
It implements strong input validation, SQL injection prevention, authentication, and RBAC.

## Features

* Secure input validation & sanitization
* Parameterized SQL queries
* Authentication with bcrypt password hashing
* Role-based access control (RBAC)
* Protection against SQL injection and XSS
* Automated unit tests validating all features

## Vulnerabilities Identified

1. **SQL Injection** via unsafe string concatenation in queries.
   ✅ Fixed by converting all queries to parameterized form.
2. **Cross-Site Scripting (XSS)** via unsanitized HTML output.
   ✅ Fixed by escaping all user-provided data before rendering.
3. **Weak Authentication** storing plaintext passwords.
   ✅ Fixed by hashing with bcrypt.
4. **Authorization Bypass** allowing users to access admin pages.
   ✅ Fixed by adding role-based middleware checks.

## Copilot Assistance

* Suggested regex sanitization for input fields.
* Generated secure parameterized query templates.
* Helped scaffold test cases for injection and XSS simulations.
* Assisted in debugging Flask route logic and auth flow.

## How to Run

```
pip install flask bcrypt pytest
python app.py
pytest
```

## License

MIT



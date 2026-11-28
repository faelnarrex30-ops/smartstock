"""SmartStock configuration template (copy to instance/config.py)."""
# SmartStock configuration template.
# 1. Copy this file to:  instance/config.py
# 2. Put your own SECRET_KEY. Never commit instance/config.py to Git.
#    You can make a key with:  python -c "import secrets; print(secrets.token_hex(32))"

SECRET_KEY = "replace-with-your-own-random-key"

# Default reorder level for products added by Staff (Owner can change it per product).
# Placeholder until the Go-Mart owner confirms real values (SRS 8.1).
DEFAULT_REORDER_LEVEL = 5

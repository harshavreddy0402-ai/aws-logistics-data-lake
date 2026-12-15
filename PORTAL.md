# Interactive analytics portal

Run in the repository root in VS Code Terminal:

```bash
python3 portal.py
```

Open http://127.0.0.1:8768 in your browser. Stop with Ctrl+C. Override the port with `--port 9000`.

Navigate through the overview and domain-specific workspace pages. Search, filter, sort, inspect individual records, paginate, and download the filtered CSV from record pages. Charts and KPIs reflect the complete loaded snapshot; filters affect only the records and export. Restart to refresh. The portal binds only to localhost and uses synthetic portfolio data; it is not a production service.

Run portal smoke tests: `python3 -m unittest test_portal.py`.

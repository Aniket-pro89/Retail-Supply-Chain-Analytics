# PostgreSQL Setup & Database Load Guide

Follow these steps once to stand up the `retail_supply_chain` database on Windows.

## 1. Install PostgreSQL
1. Download the installer: <https://www.postgresql.org/download/windows/> (EDB installer, v14 or newer).
2. Run it. When prompted, set a password for the `postgres` superuser — **remember it**.
3. Keep the default port **5432** and install the bundled **pgAdmin** + **command-line tools**.
4. Add the `bin` folder to PATH (so `psql` works in Git Bash), typically:
   `C:\Program Files\PostgreSQL\16\bin`
   Then restart your terminal and verify:
   ```bash
   psql --version
   ```

## 2. Create the database
```bash
# You'll be prompted for the postgres password you set during install.
createdb -U postgres retail_supply_chain
```
(If `createdb` isn't found, open **SQL Shell (psql)** from the Start menu and run
`CREATE DATABASE retail_supply_chain;`.)

## 3. Build the schema and load the data
Run these **from the project root** (`Retail-Supply-Chain-Analytics/`) so the
relative `data/raw/...` paths inside `insert_data.sql` resolve:
```bash
psql -U postgres -d retail_supply_chain -f sql/schema.sql
psql -U postgres -d retail_supply_chain -f sql/insert_data.sql
```

## 4. Expected output (verification)
`insert_data.sql` prints a verification block. You should see:

```
=== Row counts per table ===
 table_name  | count
-------------+-------
 customers   |   300
 employees   |    25
 inventory   |   192
 order_items |  7991
 orders      |  3200
 products    |    32
 returns     |   491
 shipping    |  3200
 suppliers   |     8
 warehouses  |     6

=== Orphan-key check (all should be 0) ===
 items_without_order | orders_without_customer | shipping_without_order
---------------------+-------------------------+------------------------
                   0 |                       0 |                      0

=== Business sanity: net revenue of Completed orders (INR) ===
 completed_net_revenue_inr
---------------------------
 1,00,08,39,630
```

## 5. Run the analysis queries
```bash
psql -U postgres -d retail_supply_chain -f sql/queries.sql
```

## Troubleshooting
| Problem | Fix |
|---------|-----|
| `psql: command not found` | Add PostgreSQL `bin` to PATH, restart terminal. |
| `could not open file ... orders.csv` | Run `psql` from the **project root**, not from `sql/`. |
| `password authentication failed` | Use the password set during install; or edit `pg_hba.conf` to `trust` for local dev. |
| Re-run from scratch | `schema.sql` starts with `DROP TABLE ... CASCADE`, so just re-run both scripts. |

# Entity-Relationship Diagram — Retail Supply Chain Analytics

Normalized (3NF) operational model for **BharatMart Retail Pvt. Ltd.**
GitHub renders the Mermaid block below as a diagram automatically.

```mermaid
erDiagram
    SUPPLIERS   ||--o{ PRODUCTS     : "supplies"
    PRODUCTS    ||--o{ INVENTORY    : "stocked as"
    WAREHOUSES  ||--o{ INVENTORY    : "holds"
    CUSTOMERS   ||--o{ ORDERS       : "places"
    EMPLOYEES   ||--o{ ORDERS       : "handles"
    WAREHOUSES  ||--o{ ORDERS       : "fulfills"
    ORDERS      ||--o{ ORDER_ITEMS  : "contains"
    PRODUCTS    ||--o{ ORDER_ITEMS  : "sold in"
    ORDERS      ||--|| SHIPPING     : "shipped by"
    ORDER_ITEMS ||--o{ RETURNS      : "may be returned"
    ORDERS      ||--o{ RETURNS      : "against"
    PRODUCTS    ||--o{ RETURNS      : "of"

    SUPPLIERS {
        varchar  supplier_id PK
        varchar  supplier_name
        varchar  region
        numeric  rating
        int      lead_time_days
    }
    PRODUCTS {
        varchar  product_id PK
        varchar  category
        varchar  supplier_id FK
        numeric  unit_cost
        numeric  unit_price
    }
    WAREHOUSES {
        varchar  warehouse_id PK
        varchar  region
        int      capacity_units
    }
    EMPLOYEES {
        varchar  employee_id PK
        varchar  role
        varchar  region
        date     hire_date
    }
    CUSTOMERS {
        varchar  customer_id PK
        varchar  segment
        varchar  region
        date     signup_date
    }
    INVENTORY {
        varchar  product_id PK,FK
        varchar  warehouse_id PK,FK
        int      stock_on_hand
        int      reorder_level
        int      safety_stock
    }
    ORDERS {
        varchar  order_id PK
        varchar  customer_id FK
        varchar  employee_id FK
        varchar  warehouse_id FK
        date     order_date
        varchar  order_status
    }
    ORDER_ITEMS {
        varchar  order_line_id PK
        varchar  order_id FK
        varchar  product_id FK
        int      quantity
        numeric  unit_price
        numeric  discount
        numeric  net_amount
    }
    SHIPPING {
        varchar  shipping_id PK
        varchar  order_id FK
        varchar  ship_mode
        int      promised_days
        int      actual_days
        boolean  on_time
    }
    RETURNS {
        varchar  return_id PK
        varchar  order_line_id FK
        varchar  order_id FK
        varchar  product_id FK
        varchar  reason
        numeric  refund_amount
    }
```

## Relationship cardinality (read as "one … to many …")

| Parent | Child | Cardinality | Meaning |
|--------|-------|-------------|---------|
| suppliers | products | 1 : N | one supplier provides many products |
| products | inventory | 1 : N | a product is stocked in many warehouses |
| warehouses | inventory | 1 : N | a warehouse holds many products |
| customers | orders | 1 : N | a customer places many orders |
| employees | orders | 1 : N | an employee handles many orders |
| warehouses | orders | 1 : N | a warehouse fulfills many orders |
| orders | order_items | 1 : N | an order contains many line items |
| products | order_items | 1 : N | a product appears in many order lines |
| orders | shipping | 1 : 1 | each order has exactly one shipment |
| order_items | returns | 1 : N | a line item can be returned |

## Normalization summary
- **1NF** — atomic columns, no repeating groups (achieved by splitting orders → order_items).
- **2NF** — every non-key column depends on the *whole* key (e.g. inventory attributes depend on the full product+warehouse key).
- **3NF** — no transitive dependencies (e.g. a customer's `region` lives only in `customers`, not copied into `orders`).

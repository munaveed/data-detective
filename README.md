# AI Data Detective

Finds days when an online store's data looks wrong, and (coming next) uses an AI
agent to work out why. Work in progress.

## Working now
- Loads the Olist orders and payments files into PostgreSQL
- Flags days when sales per order are far from normal
- Adds four known mistakes to a working copy, and repairs each one
- Automated tests for all of the above

See the [project document](docs/project-document.md) for the plan and architecture.

## Run it
1. Put `olist_orders_dataset.csv` and `olist_order_payments_dataset.csv` in `data/`
2. Run `sql/create_tables.sql` on your database, then run `load_data.py`
3. Run `python demo.py`, then `python -m pytest`

Data: [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/olistbr/brazilian-ecommerce).
The data files are not included in this repository.

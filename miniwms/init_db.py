from miniwms.db import Base, SessionLocal, engine
from miniwms.models import Item, Stock

SAMPLE_ITEMS = [
    ("ITEM-001", "Wireless Mouse", "A-01-01", 120),
    ("ITEM-002", "USB-C Cable 1m", "A-01-02", 300),
    ("ITEM-003", "Mechanical Keyboard", "B-02-01", 45),
    ("ITEM-004", "27in Monitor", "C-03-01", 20),
    ("ITEM-005", "Laptop Stand", "B-02-04", 75),
]


def main():
    Base.metadata.create_all(engine)

    with SessionLocal() as db:
        for item_nbr, item_name, location, qty in SAMPLE_ITEMS:
            if db.get(Item, item_nbr) is not None:
                continue
            db.add(Item(item_nbr=item_nbr, item_name=item_name))
            db.add(Stock(item_nbr=item_nbr, location=location, qty=qty, reserved_qty=0))
        db.commit()

    print("Tables created and sample items inserted.")


if __name__ == "__main__":
    main()

import uuid
from datetime import datetime

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from miniwms.db import get_db
from miniwms.models import Item, Log, Order, OrderStatus

SERVICE_NAME = "order_service"

app = FastAPI(title="MiniWMS Order Service")


class OrderCreate(BaseModel):
    item_nbr: str = Field(min_length=1, max_length=50)
    qty: int = Field(gt=0)
    cust_name: str = Field(min_length=1, max_length=200)
    origin_addr: str = Field(min_length=1, max_length=500)
    cust_addr: str = Field(min_length=1, max_length=500)


class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    item_nbr: str
    qty: int
    cust_name: str
    origin_addr: str
    cust_addr: str
    status: OrderStatus
    created_at: datetime


@app.post("/orders", response_model=OrderOut, status_code=201)
def create_order(payload: OrderCreate, db: Session = Depends(get_db)):
    request_id = str(uuid.uuid4())

    if db.get(Item, payload.item_nbr) is None:
        raise HTTPException(status_code=422, detail=f"Unknown item_nbr {payload.item_nbr}")

    order = Order(**payload.model_dump(), status=OrderStatus.CREATED)
    db.add(order)
    db.flush()

    db.add(
        Log(
            service=SERVICE_NAME,
            level="INFO",
            message=f"Order {order.id} created for {payload.qty} x {payload.item_nbr}",
            request_id=request_id,
            order_id=order.id,
        )
    )
    db.commit()
    db.refresh(order)
    return order


@app.get("/orders/{order_id}", response_model=OrderOut)
def get_order(order_id: int, db: Session = Depends(get_db)):
    order = db.get(Order, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db

app = FastAPI(title="Week 1 - Smart Inventory Starter")


@app.get("/")
def home():
    return {"message": "FastAPI Week 1 is running!"}


@app.patch("/items/{item_id}", response_model=schemas.ItemResponse)
def update_item(
    item_id: int,
    item_update: schemas.ItemUpdate,
    db: Session = Depends(get_db),
):
    item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")

    # Keep omitted fields unchanged in this partial update.
    update_data = item_update.model_dump(exclude_unset=True)
    if any(value is None for value in update_data.values()):
        raise HTTPException(status_code=422, detail="Item fields cannot be null")

    if "name" in update_data:
        item.name = update_data["name"]
    if "quantity" in update_data:
        item.quantity = update_data["quantity"]
    if "min_stock" in update_data:
        item.min_stock = update_data["min_stock"]

    # Recalculate the derived alert once after all its source fields are updated.
    item.low_stock_alert = item.quantity <= item.min_stock
    db.commit()
    # Refresh to read the committed row before returning it.
    db.refresh(item)
    return item


@app.post("/items", response_model=schemas.ItemResponse, status_code=201)
def create_item(payload: schemas.ItemCreate, db: Session = Depends(get_db)):
    # Store the alert from the item's initial quantity and threshold.
    low_stock_alert = payload.quantity <= payload.min_stock
    db_item = models.Item(
        name=payload.name,
        quantity=payload.quantity,
        min_stock=payload.min_stock,
        low_stock_alert=low_stock_alert,
    )
    db.add(db_item)
    db.commit()
    # Refresh to load the database-generated id.
    db.refresh(db_item)
    return db_item


@app.get("/items", response_model=list[schemas.ItemResponse])
def list_items(low_stock_only: bool = False, db: Session = Depends(get_db)):
    query = db.query(models.Item)
    if low_stock_only:
        query = query.filter(models.Item.low_stock_alert.is_(True))
    return query.order_by(models.Item.id.asc()).all()


@app.get("/items/{item_id}", response_model=schemas.ItemResponse)
def get_single_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


@app.delete("/items/{item_id}")
def delete_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")

    deleted_id = item.id
    db.delete(item)
    db.commit()
    return {"message": "Item deleted", "deleted_id": deleted_id}

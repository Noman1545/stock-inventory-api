from fastapi import Body, FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Week 1 - Smart Inventory Starter")

items_db = []


class ItemCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    quantity: int = Field(..., ge=0)
    min_stock: int = Field(default=5, ge=0)


class ItemResponse(ItemCreate):
    id: int
    low_stock_alert: bool


class ItemUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    quantity: int | None = Field(default=None, ge=0)
    min_stock: int | None = Field(default=None, ge=0)


@app.get("/")
def home():
    return {"message": "FastAPI Week 1 is running!"}


@app.patch("/items/{item_id}", response_model=ItemResponse)
def update_item(
    item_id: int,
    item_update: ItemUpdate = Body(
        openapi_examples={
            "quantity_only": {
                "summary": "Update only the quantity",
                "value": {"quantity": 10},
            }
        }
    ),
):
    for item in items_db:
        if item["id"] == item_id:
            break
    else:
        raise HTTPException(status_code=404, detail="Item not found")

    update_data = item_update.model_dump(exclude_unset=True)
    if any(value is None for value in update_data.values()):
        raise HTTPException(status_code=422, detail="Item fields cannot be null")

    item.update(update_data)
    item["low_stock_alert"] = item["quantity"] <= item["min_stock"]
    return item


@app.post("/items", response_model=ItemResponse, status_code=201)
def create_item(item: ItemCreate):
    new_item = {
        "id": len(items_db) + 1,
        "name": item.name,
        "quantity": item.quantity,
        "min_stock": item.min_stock,
        "low_stock_alert": item.quantity <= item.min_stock,
    }
    items_db.append(new_item)
    return new_item


@app.get("/items", response_model=list[ItemResponse])
def get_items(low_stock_only: bool = False):
    if low_stock_only:
        return [i for i in items_db if i["low_stock_alert"]]
    return items_db


@app.get("/items/{item_id}", response_model=ItemResponse)
def get_single_item(item_id: int):
    for item in items_db:
        if item["id"] == item_id:
            return item
    raise HTTPException(status_code=404, detail="Item not found")


@app.delete("/items/{item_id}")
def delete_item(item_id: int):
    for index, item in enumerate(items_db):
        if item["id"] == item_id:
            deleted = items_db.pop(index)
            return {"message": "Item deleted", "deleted_id": deleted["id"]}
    raise HTTPException(status_code=404, detail="Item not found")


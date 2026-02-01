from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from backend.database import db

app = FastAPI()

class ProductSchema(BaseModel):
    id: Optional[int] = None
    name: str
    category: str
    price: float
    stock: int
    description: str

@app.post("/auth/login")
def login(u: dict):
    with db.get_conn() as conn:
        res = conn.execute("SELECT * FROM users WHERE username=? AND password=?", (u['username'], u['password'])).fetchone()
        if not res: raise HTTPException(401)
        return dict(res)

@app.post("/auth/register")
def reg(u: dict):
    with db.get_conn() as conn:
        try:
            conn.execute("INSERT INTO users (username, password, role) VALUES (?, ?, 'user')", (u['username'], u['password']))
            conn.commit()
        except: raise HTTPException(400)

@app.get("/products")
def get_p():
    with db.get_conn() as conn: 
        return [dict(r) for r in conn.execute("SELECT * FROM products").fetchall()]

@app.post("/products")
def add_p(p: ProductSchema):
    with db.get_conn() as conn:
        conn.execute("INSERT INTO products (name, category, price, stock, description) VALUES (?,?,?,?,?)",
                    (p.name, p.category, p.price, p.stock, p.description))
        conn.commit()

@app.put("/products")
def upd_p(p: ProductSchema):
    with db.get_conn() as conn:
        conn.execute("UPDATE products SET name=?, category=?, price=?, stock=?, description=? WHERE id=?",
                    (p.name, p.category, p.price, p.stock, p.description, p.id))
        conn.commit()

@app.post("/orders")
def order(o: dict):
    with db.get_conn() as conn:
        # Save Order
        conn.execute("INSERT INTO orders (username, total_amount, items_json) VALUES (?,?,?)",
                    (o['username'], o['total_amount'], o['items_json']))
        # Deduct Stock (Logical Loop)
        import json
        items = json.loads(o['items_json'])
        for pid, qty in items.items():
            conn.execute("UPDATE products SET stock = stock - ? WHERE id = ?", (qty, int(pid)))
        conn.commit()

@app.get("/analytics")
def stats():
    with db.get_conn() as conn:
        rev = conn.execute("SELECT SUM(total_amount) FROM orders").fetchone()[0] or 0
        cnt = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
        low = conn.execute("SELECT COUNT(*) FROM products WHERE stock < 5").fetchone()[0]
        val = conn.execute("SELECT SUM(price * stock) FROM products").fetchone()[0] or 0
        return {"revenue": rev, "orders": cnt, "low_stock": low, "inventory_value": val}
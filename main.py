from fastapi import FastAPI,Depends
from fastapi.middleware.cors import CORSMiddleware
from models import Product
from database import session,engine
import database_models
from sqlalchemy.orm import Session

app= FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"]
)


database_models.Base.metadata.create_all(bind=engine)
@app.get("/")
def greet():
    return {"message": "welcome to telusko track"}

products=[
    Product(id=1,name="phone",description="budget phone",price=99,quantity=10),
    Product(id=2,name="Iphone",description="expensive phone",price=999,quantity=10),
    Product(id=3,name="samsung phone",description="middle range phone",price=990,quantity=10),
    Product(id=4,name="xiaomi phone",description="low budget phone",price=299,quantity=10),
]

def get_db():
    db=session()
    try:
        yield db
    finally:
        db.close()


def init_db():
    db= session()
    count= db.query(database_models.Product).count

    if count == 0:
        for product in products:
            db.add(database_models.Product(**product.model_dump()))
        db.commit()

init_db()
   

@app.get("/products")
def get_all_products(db:Session= Depends(get_db)):
    db_products=db.query(database_models.Product).all()
    return db_products

@app.get("/products/{id}")
def get_one_product(id: int,db:Session= Depends(get_db)):
    db_product=db.query(database_models.Product).filter(database_models.Product.id==id).first()
    if db_product:
        return db_product
    return {"message": "product not found"}

@app.post("/products")
def add_one_product(product: Product,db:Session= Depends(get_db)):
    db.add(database_models.Product(**product.model_dump()))
    db.commit()
    return {"message": "product added successfully"}

@app.put("/products/{id}")
def update_product(id: int,product: Product,db:Session= Depends(get_db)):
    db_product=db.query(database_models.Product).filter(database_models.Product.id==id).first()
    if db_product:
        db_product.name = product.name
        db_product.description=product.description
        db_product.price=product.price
        db_product.quantity=product.quantity
        db.commit()
        return "product updated successfully"
    else:
        return "no produt found"
    
@app.delete("/products/{id}")
def delete_product(id: int,db:Session= Depends(get_db)):
    db_product=db.query(database_models.Product).filter(database_models.Product.id==id).first()
    if db_product:
        db.delete(db_product)
        db.commit()
        return "product deleted successfully"
    else:
        return "no produt found"


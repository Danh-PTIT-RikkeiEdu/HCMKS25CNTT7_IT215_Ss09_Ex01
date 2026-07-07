from fastapi import FastAPI, status, Depends #them Depends
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker, Session #them Session


DATABASE_URL = "mysql+pymysql://root:1234@localhost:3306/ecommerce_db"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class ProductModel(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    sku = Column(String(50), unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    price = Column(Float, nullable=False)

class ProductCreate(BaseModel):
    sku: str
    name: str
    price: float

app = FastAPI()

Base.metadata.create_all(bind=engine) # Tự động tạo bảng, nào có rồi thì bỏ qua

# tạo hàm tự đóng mở Session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/products", status_code=status.HTTP_201_CREATED)  
def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    db = SessionLocal() # Mở kết nối MySQL
    
    new_product = ProductModel(
        sku=product.sku,
        name=product.name,
        price=product.price
    )
    db.add(new_product) # Thêm vào session
    db.commit() # Lưu dữ liệu vào db
    db.refresh(new_product) # Cập nhật ttin như id tự động tăng
    
    return {
        "message": "Product prepared successfully", 
        "data": {
            "id": new_product.id,
            "sku": new_product.sku,
            "name": new_product.name,
            "price": new_product.price
        }
    }

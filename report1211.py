from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi import Form

app = FastAPI()

products = [
    {"id": 1, "name": "키보드", "price": 35000, "stock": 10},
    {"id": 2, "name": "마우스", "price": 20000, "stock": 15},
    {"id": 3, "name": "모니터", "price": 250000, "stock": 5},
    {"id": 4, "name": "책상", "price": 150000, "stock": 3},
    {"id": 5, "name": "의자", "price": 80000, "stock": 8}
]


# 문제 1. 상품 목록 조회
@app.get("/products")
def product_list(size: int | None = None):

    # size가 0 이하이면 400으로 응답
    if size is not None and size <= 0:
        raise HTTPException(status_code=400, detail="잘못된 입력입니다.")

    # size를 전달하지 않으면 전체 상품을 반환
    if size is None:
        result = products

    # size만큼 앞에서부터 상품을 가져온다.
    # size가 전체 상품 개수보다 크면 존재하는 상품만 반환한다.
    else:
        result = products[:size]

    # 조회된 상품 개수와 상품 목록을 반환
    return {
        "count": len(result),
        "products": result
    }


# 문제 2. 상품 상세 조회
@app.get("/products/{product_id}")
def get_product(product_id: int):
    for product in products:
        if product["id"] == product_id:
            return product

    raise HTTPException(status_code=404, detail="상품을 찾을 수 없습니다.")


# 문제 3. 상품 등록
class ProductCreate(BaseModel):
    name: str
    price: int
    stock: int


@app.post("/products", status_code=201)
def create_product(product: ProductCreate):

    # 상품 이름이 비어 있거나 공백인지 확인
    name = product.name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="상품 이름을 입력하세요.")

    # 가격은 0보다 커야 한다.
    if product.price <= 0:
        raise HTTPException(status_code=400, detail="가격은 0보다 커야 합니다.")

    # 재고는 0 이상이어야 한다.
    if product.stock < 0:
        raise HTTPException(status_code=400, detail="재고는 0 이상이어야 합니다.")

    # 동일한 이름의 상품이 있는지 확인
    for p in products:
        if p["name"] == name:
            raise HTTPException(status_code=409, detail="이미 등록된 상품입니다.")

    # 새로운 상품 정보 만들기
    new_product = {
        "id": len(products) + 1,
        "name": name,
        "price": product.price,
        "stock": product.stock
    }

    # 상품 목록에 추가
    products.append(new_product)

    # 등록된 상품 반환
    return new_product


# 문제 4. 상품 주문
@app.post("/orders")
def create_order(
    product_id: int = Form(),
    quantity: int = Form(),
    customer: str = Form()
):
    # 주문 수량 검사
    if quantity < 1:
        raise HTTPException(status_code=400, detail="주문 수량은 1개 이상이어야 합니다.")

    # 주문자 이름 검사
    customer = customer.strip()

    if not customer:
        raise HTTPException(status_code=400, detail="주문자 이름을 입력하세요.")

    # 상품 찾기
    product = None

    for item in products:
        if item["id"] == product_id:
            product = item
            break

    # 상품이 존재하지 않으면 오류
    if product is None:
        raise HTTPException(status_code=404, detail="존재하지 않는 상품입니다.")

    # 재고 확인
    if product["stock"] < quantity:
        raise HTTPException(status_code=400, detail="재고가 부족합니다.")

    # 총 주문 금액 계산
    total_price = product["price"] * quantity

    # 재고 감소
    product["stock"] -= quantity

    # 결과
    return {
        "message": "주문이 완료되었습니다.",
        "customer": customer,
        "product_id": product_id,
        "product_name": product["name"],
        "quantity": quantity,
        "total_price": total_price,
        "remaining_stock": product["stock"]
    }
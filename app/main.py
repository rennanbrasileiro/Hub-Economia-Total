from __future__ import annotations

import hashlib
import secrets
from datetime import UTC, datetime, timedelta
from enum import Enum
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, EmailStr
from sqlmodel import Field, SQLModel, Session, create_engine, func, select

app = FastAPI(title="Economia Total API", version="1.1.0")
templates = Jinja2Templates(directory="templates")

engine = create_engine("sqlite:///economia_total.db", connect_args={"check_same_thread": False})
security = HTTPBearer(auto_error=False)


# =========================
# Domain models
# =========================


class Role(str, Enum):
    USER = "user"
    ADMIN = "admin"


class OfferType(str, Enum):
    RETAIL = "retail"
    COUPON = "coupon"
    TRAVEL = "travel"
    AUCTION = "auction"


class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: EmailStr = Field(unique=True, index=True)
    password_hash: str
    role: Role = Field(default=Role.USER)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class AccessToken(SQLModel, table=True):
    token: str = Field(primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    expires_at: datetime


class Source(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True, unique=True)
    source_type: str
    active: bool = True
    reliability_score: float = 0.8
    frequency_minutes: int = 60
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class SourceRun(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    source_id: int = Field(foreign_key="source.id")
    status: str
    collected_items: int = 0
    error_message: Optional[str] = None
    started_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    finished_at: Optional[datetime] = None


class Offer(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    source_id: int = Field(foreign_key="source.id", index=True)
    offer_type: OfferType
    title: str = Field(index=True)
    merchant: str = Field(index=True)
    category: str = Field(index=True)
    url: str
    current_price: float
    previous_price: float
    shipping_cost: float = 0
    expires_at: datetime = Field(index=True)
    stock: int = 0
    coupon_code: Optional[str] = None
    cashback_pct: float = 0
    location: Optional[str] = None
    fingerprint: str = Field(unique=True, index=True)
    confidence_score: float = 0.8
    opportunity_score: float = 0
    status: str = "active"
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class OfferHistory(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    offer_id: int = Field(foreign_key="offer.id", index=True)
    price: float
    captured_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class CouponValidation(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    offer_id: int = Field(foreign_key="offer.id", index=True)
    code: str
    success: bool
    message: str
    validated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class TravelDeal(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    origin: str = Field(index=True)
    destination: str = Field(index=True)
    departure_date: datetime
    return_date: Optional[datetime] = None
    price: float
    airline: str
    score: float = 0


class AuctionLot(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    city: str = Field(index=True)
    lot_type: str
    min_bid: float
    appraisal_value: float
    closing_at: datetime
    score: float = 0


class UserAlert(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    category: Optional[str] = None
    merchant: Optional[str] = None
    target_price: Optional[float] = None
    keyword: Optional[str] = None
    active: bool = True
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class WatchlistItem(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    offer_id: int = Field(foreign_key="offer.id", index=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class AffiliateClick(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    offer_id: int = Field(foreign_key="offer.id", index=True)
    partner: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class Subscription(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    plan: str
    status: str
    started_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class Notification(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    alert_id: Optional[int] = Field(default=None, foreign_key="useralert.id")
    title: str
    body: str
    sent: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


# =========================
# Schemas
# =========================


class LoginInput(BaseModel):
    email: EmailStr
    password: str


class RegisterInput(LoginInput):
    role: Role = Role.USER


class SourceCreate(BaseModel):
    name: str
    source_type: str
    reliability_score: float = 0.8
    frequency_minutes: int = 60


class OfferCreate(BaseModel):
    source_id: int
    offer_type: OfferType
    title: str
    merchant: str
    category: str
    url: str
    current_price: float
    previous_price: float
    shipping_cost: float = 0
    expires_at: datetime
    stock: int = 0
    coupon_code: Optional[str] = None
    cashback_pct: float = 0
    location: Optional[str] = None


class CouponValidateInput(BaseModel):
    offer_id: int
    code: str


class AlertCreate(BaseModel):
    category: Optional[str] = None
    merchant: Optional[str] = None
    target_price: Optional[float] = None
    keyword: Optional[str] = None


# =========================
# Helpers
# =========================


def get_session():
    with Session(engine) as session:
        yield session


def hash_password(raw: str) -> str:
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def verify_password(raw: str, hashed: str) -> bool:
    return hash_password(raw) == hashed


def score_offer(current: float, previous: float, shipping: float, confidence: float, time_left_hours: float) -> float:
    apparent_discount = max(previous - current, 0) / previous if previous > 0 else 0
    shipping_penalty = min(shipping / max(current, 1), 1)
    urgency_boost = 1 if time_left_hours <= 24 else 0.4
    score = (apparent_discount * 50) + (confidence * 30) + (urgency_boost * 15) - (shipping_penalty * 10)
    return round(max(min(score, 100), 0), 2)


def build_fingerprint(offer_type: OfferType, merchant: str, title: str) -> str:
    return f"{offer_type}-{merchant}-{title}".lower().replace(" ", "-")


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    session: Session = Depends(get_session),
) -> User:
    if not credentials:
        raise HTTPException(status_code=401, detail="Missing token")
    token = session.get(AccessToken, credentials.credentials)
    if not token or token.expires_at < datetime.now(UTC):
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    user = session.get(User, token.user_id)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != Role.ADMIN:
        raise HTTPException(status_code=403, detail="Admin only")
    return user


def ensure_offer_active(offer: Offer) -> bool:
    if offer.status != "active":
        return False
    if offer.expires_at < datetime.now(UTC):
        return False
    if offer.stock <= 0:
        return False
    return True


def apply_alerts_and_create_notifications(session: Session) -> int:
    users_alerts = session.exec(select(UserAlert).where(UserAlert.active == True)).all()
    offers = session.exec(select(Offer).where(Offer.status == "active")).all()

    notifications_created = 0
    for alert in users_alerts:
        for offer in offers:
            if not ensure_offer_active(offer):
                continue
            if alert.category and offer.category != alert.category:
                continue
            if alert.merchant and offer.merchant != alert.merchant:
                continue
            if alert.target_price is not None and offer.current_price > alert.target_price:
                continue
            if alert.keyword and alert.keyword.lower() not in offer.title.lower():
                continue

            msg = f"{offer.title} por R$ {offer.current_price} (score {offer.opportunity_score})"
            exists = session.exec(
                select(Notification).where(
                    Notification.user_id == alert.user_id,
                    Notification.alert_id == alert.id,
                    Notification.title == "Nova oportunidade",
                    Notification.body == msg,
                )
            ).first()
            if exists:
                continue

            session.add(
                Notification(
                    user_id=alert.user_id,
                    alert_id=alert.id,
                    title="Nova oportunidade",
                    body=msg,
                    sent=True,
                )
            )
            notifications_created += 1

    if notifications_created:
        session.commit()
    return notifications_created


# =========================
# Startup / seed
# =========================


@app.on_event("startup")
def startup() -> None:
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        admin = session.exec(select(User).where(User.email == "admin@economiatotal.local")).first()
        if not admin:
            session.add(
                User(
                    email="admin@economiatotal.local",
                    password_hash=hash_password("admin123"),
                    role=Role.ADMIN,
                )
            )
            session.commit()

        if session.exec(select(Source)).first() is None:
            session.add_all(
                [
                    Source(name="Varejo Brasil", source_type="api"),
                    Source(name="Viagem Flash", source_type="feed"),
                    Source(name="Leilões Premium", source_type="scraper"),
                ]
            )
            session.commit()

        if session.exec(select(Offer)).first() is None:
            now = datetime.now(UTC)
            s1 = session.exec(select(Source).where(Source.name == "Varejo Brasil")).first()
            s2 = session.exec(select(Source).where(Source.name == "Viagem Flash")).first()
            s3 = session.exec(select(Source).where(Source.name == "Leilões Premium")).first()

            offers = [
                Offer(
                    source_id=s1.id,
                    offer_type=OfferType.RETAIL,
                    title="Smart TV 55 4K",
                    merchant="Loja X",
                    category="eletronicos",
                    url="https://example.com/tv55",
                    current_price=2399,
                    previous_price=3199,
                    shipping_cost=59,
                    expires_at=now + timedelta(days=2),
                    stock=18,
                    cashback_pct=4,
                    location="Brasil",
                    fingerprint="retail-loja-x-smart-tv-55-4k",
                ),
                Offer(
                    source_id=s1.id,
                    offer_type=OfferType.COUPON,
                    title="Cupom Farmácia 20%",
                    merchant="Farmacia Boa",
                    category="saude",
                    url="https://example.com/farmacia",
                    current_price=80,
                    previous_price=100,
                    shipping_cost=0,
                    expires_at=now + timedelta(hours=8),
                    stock=999,
                    coupon_code="SAUDE20",
                    location="Brasil",
                    fingerprint="coupon-farmacia-boa-cupom-farmacia-20",
                ),
                Offer(
                    source_id=s2.id,
                    offer_type=OfferType.TRAVEL,
                    title="Recife → São Paulo ida e volta",
                    merchant="Viagem Flash",
                    category="viagens",
                    url="https://example.com/flight",
                    current_price=689,
                    previous_price=980,
                    shipping_cost=0,
                    expires_at=now + timedelta(hours=20),
                    stock=5,
                    location="REC/GRU",
                    fingerprint="travel-viagem-flash-recife-→-são-paulo-ida-e-volta",
                ),
                Offer(
                    source_id=s3.id,
                    offer_type=OfferType.AUCTION,
                    title="Apartamento 2 quartos em Recife",
                    merchant="Leilões Premium",
                    category="leiloes-imoveis",
                    url="https://example.com/auction",
                    current_price=180000,
                    previous_price=260000,
                    shipping_cost=0,
                    expires_at=now + timedelta(days=10),
                    stock=1,
                    location="Recife",
                    fingerprint="auction-leilões-premium-apartamento-2-quartos-em-recife",
                ),
            ]

            for offer in offers:
                hours_left = max((offer.expires_at - now).total_seconds() / 3600, 0)
                offer.opportunity_score = score_offer(
                    offer.current_price,
                    offer.previous_price,
                    offer.shipping_cost,
                    offer.confidence_score,
                    hours_left,
                )
                session.add(offer)
            session.commit()

            stored = session.exec(select(Offer)).all()
            history_items: list[OfferHistory] = []
            for offer in stored:
                history_items.append(OfferHistory(offer_id=offer.id, price=offer.previous_price))
                history_items.append(OfferHistory(offer_id=offer.id, price=offer.current_price))
            session.add_all(history_items)

            session.add(
                TravelDeal(
                    origin="REC",
                    destination="GRU",
                    departure_date=now + timedelta(days=15),
                    return_date=now + timedelta(days=22),
                    price=689,
                    airline="AZU",
                    score=87,
                )
            )
            session.add(
                AuctionLot(
                    title="Casa 3 quartos",
                    city="Recife",
                    lot_type="imovel",
                    min_bid=220000,
                    appraisal_value=340000,
                    closing_at=now + timedelta(days=12),
                    score=82,
                )
            )
            session.commit()


# =========================
# Public/UI endpoints
# =========================


@app.get("/health")
def healthcheck() -> dict[str, str]:
    return {"status": "ok", "service": "economia-total-api"}


@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request, session: Session = Depends(get_session)):
    offers = session.exec(select(Offer).where(Offer.status == "active").order_by(Offer.opportunity_score.desc())).all()
    top = [o for o in offers if ensure_offer_active(o)][:10]
    total_savings = round(sum(max(o.previous_price - o.current_price, 0) for o in top), 2)
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "top_offers": top,
            "total_savings": total_savings,
            "now": datetime.now(UTC),
        },
    )


# =========================
# Auth
# =========================


@app.post("/auth/register")
def register(data: RegisterInput, session: Session = Depends(get_session)):
    if data.role != Role.USER:
        raise HTTPException(status_code=403, detail="Public registration is restricted to user accounts")
    if session.exec(select(User).where(User.email == data.email)).first():
        raise HTTPException(status_code=400, detail="Email already exists")
    user = User(email=data.email, password_hash=hash_password(data.password), role=Role.USER)
    session.add(user)
    session.commit()
    session.refresh(user)
    return {"id": user.id, "email": user.email, "role": user.role}


@app.post("/auth/login")
def login(data: LoginInput, session: Session = Depends(get_session)):
    user = session.exec(select(User).where(User.email == data.email)).first()
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token_value = secrets.token_urlsafe(32)
    token = AccessToken(
        token=token_value,
        user_id=user.id,
        expires_at=datetime.now(UTC) + timedelta(hours=24),
    )
    session.add(token)
    session.commit()
    return {"access_token": token_value, "token_type": "bearer", "role": user.role}


# =========================
# Sources and ingestion
# =========================


@app.get("/sources", dependencies=[Depends(require_admin)])
def list_sources(session: Session = Depends(get_session)):
    return session.exec(select(Source)).all()


@app.post("/sources", dependencies=[Depends(require_admin)])
def create_source(payload: SourceCreate, session: Session = Depends(get_session)):
    exists = session.exec(select(Source).where(Source.name == payload.name)).first()
    if exists:
        raise HTTPException(status_code=409, detail="Source already exists")
    source = Source(**payload.model_dump())
    session.add(source)
    session.commit()
    session.refresh(source)
    return source


@app.post("/admin/ingestion/run", dependencies=[Depends(require_admin)])
def run_ingestion(session: Session = Depends(get_session)):
    source = session.exec(select(Source).where(Source.name == "Varejo Brasil")).first()
    if not source:
        raise HTTPException(status_code=404, detail="Source not configured")

    run = SourceRun(source_id=source.id, status="running")
    session.add(run)
    session.commit()
    session.refresh(run)

    now = datetime.now(UTC)
    title = f"Oferta relâmpago {now.strftime('%H:%M:%S')}"
    fingerprint = build_fingerprint(OfferType.RETAIL, "Loja Z", title)
    duplicate = session.exec(select(Offer).where(Offer.fingerprint == fingerprint)).first()
    if duplicate:
        run.status = "success"
        run.collected_items = 0
        run.finished_at = datetime.now(UTC)
        session.add(run)
        session.commit()
        return {"status": "skipped", "reason": "duplicate"}

    offer = Offer(
        source_id=source.id,
        offer_type=OfferType.RETAIL,
        title=title,
        merchant="Loja Z",
        category="geral",
        url="https://example.com/flash",
        current_price=199.9,
        previous_price=299.9,
        shipping_cost=19.9,
        expires_at=now + timedelta(hours=6),
        stock=30,
        cashback_pct=1.5,
        location="Brasil",
        fingerprint=fingerprint,
        opportunity_score=score_offer(199.9, 299.9, 19.9, source.reliability_score, 6),
    )
    session.add(offer)
    session.commit()
    session.refresh(offer)

    session.add(OfferHistory(offer_id=offer.id, price=offer.current_price))

    run.status = "success"
    run.collected_items = 1
    run.finished_at = datetime.now(UTC)
    session.add(run)
    session.commit()

    return {"status": "ok", "offer_id": offer.id, "run_id": run.id}


@app.post("/admin/offers/expire", dependencies=[Depends(require_admin)])
def expire_offers(session: Session = Depends(get_session)):
    now = datetime.now(UTC)
    offers = session.exec(select(Offer).where(Offer.status == "active")).all()
    expired_count = 0
    for offer in offers:
        if offer.expires_at < now or offer.stock <= 0:
            offer.status = "expired"
            session.add(offer)
            expired_count += 1
    if expired_count:
        session.commit()
    return {"expired": expired_count}


# =========================
# Offers, coupons, alerts
# =========================


@app.get("/offers")
def list_offers(
    q: Optional[str] = None,
    category: Optional[str] = None,
    merchant: Optional[str] = None,
    location: Optional[str] = None,
    offer_type: Optional[OfferType] = None,
    max_price: Optional[float] = None,
    min_discount_pct: float = 0,
    min_score: float = 0,
    only_active: bool = True,
    session: Session = Depends(get_session),
):
    offers = session.exec(select(Offer)).all()
    filtered = []

    for offer in offers:
        discount_pct = ((offer.previous_price - offer.current_price) / offer.previous_price * 100) if offer.previous_price else 0
        if q and q.lower() not in offer.title.lower():
            continue
        if category and offer.category != category:
            continue
        if merchant and offer.merchant != merchant:
            continue
        if location and (offer.location or "").lower() != location.lower():
            continue
        if offer_type and offer.offer_type != offer_type:
            continue
        if max_price is not None and offer.current_price > max_price:
            continue
        if discount_pct < min_discount_pct:
            continue
        if offer.opportunity_score < min_score:
            continue
        if only_active and not ensure_offer_active(offer):
            continue
        filtered.append(offer)

    filtered.sort(key=lambda x: x.opportunity_score, reverse=True)
    return filtered


@app.post("/offers", dependencies=[Depends(require_admin)])
def create_offer(payload: OfferCreate, session: Session = Depends(get_session)):
    source = session.get(Source, payload.source_id)
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")

    fingerprint = build_fingerprint(payload.offer_type, payload.merchant, payload.title)
    if session.exec(select(Offer).where(Offer.fingerprint == fingerprint)).first():
        raise HTTPException(status_code=409, detail="Duplicated offer detected")

    now = datetime.now(UTC)
    hours_left = max((payload.expires_at - now).total_seconds() / 3600, 0)
    offer = Offer(
        **payload.model_dump(),
        fingerprint=fingerprint,
        confidence_score=source.reliability_score,
        opportunity_score=score_offer(
            payload.current_price,
            payload.previous_price,
            payload.shipping_cost,
            source.reliability_score,
            hours_left,
        ),
    )

    session.add(offer)
    session.commit()
    session.refresh(offer)

    session.add(OfferHistory(offer_id=offer.id, price=offer.current_price))
    session.commit()
    return offer


@app.get("/offers/{offer_id}")
def get_offer(offer_id: int, session: Session = Depends(get_session)):
    offer = session.get(Offer, offer_id)
    if not offer:
        raise HTTPException(status_code=404, detail="Offer not found")
    history = session.exec(select(OfferHistory).where(OfferHistory.offer_id == offer_id).order_by(OfferHistory.captured_at.desc())).all()
    return {"offer": offer, "history": history}


@app.post("/coupons/validate")
def validate_coupon(payload: CouponValidateInput, session: Session = Depends(get_session)):
    offer = session.get(Offer, payload.offer_id)
    if not offer:
        raise HTTPException(status_code=404, detail="Offer not found")

    valid = (
        offer.coupon_code is not None
        and payload.code.upper() == offer.coupon_code.upper()
        and ensure_offer_active(offer)
    )
    message = "Cupom válido" if valid else "Cupom inválido ou expirado"

    log = CouponValidation(offer_id=payload.offer_id, code=payload.code, success=valid, message=message)
    session.add(log)
    session.commit()
    return {"valid": valid, "message": message}


@app.post("/alerts")
def create_alert(payload: AlertCreate, user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    alert = UserAlert(user_id=user.id, **payload.model_dump())
    session.add(alert)
    session.commit()
    session.refresh(alert)
    return alert


@app.get("/alerts/me")
def my_alerts(user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    return session.exec(select(UserAlert).where(UserAlert.user_id == user.id)).all()


@app.post("/alerts/run", dependencies=[Depends(require_admin)])
def run_alerts(session: Session = Depends(get_session)):
    count = apply_alerts_and_create_notifications(session)
    return {"notifications_created": count}


@app.get("/notifications/me")
def my_notifications(user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    return session.exec(select(Notification).where(Notification.user_id == user.id).order_by(Notification.created_at.desc())).all()


# =========================
# Watchlist, travel, auctions
# =========================


@app.post("/watchlist/{offer_id}")
def add_watchlist(offer_id: int, user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    offer = session.get(Offer, offer_id)
    if not offer:
        raise HTTPException(status_code=404, detail="Offer not found")

    exists = session.exec(
        select(WatchlistItem).where(WatchlistItem.user_id == user.id, WatchlistItem.offer_id == offer_id)
    ).first()
    if exists:
        return {"message": "Already added"}

    item = WatchlistItem(user_id=user.id, offer_id=offer_id)
    session.add(item)
    session.commit()
    return item


@app.get("/watchlist/me")
def my_watchlist(user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    items = session.exec(select(WatchlistItem).where(WatchlistItem.user_id == user.id)).all()
    offers = [session.get(Offer, item.offer_id) for item in items]
    return [offer for offer in offers if offer]


@app.get("/travel/deals")
def travel_deals(
    origin: Optional[str] = Query(default=None),
    destination: Optional[str] = Query(default=None),
    max_price: Optional[float] = Query(default=None),
    session: Session = Depends(get_session),
):
    deals = session.exec(select(TravelDeal)).all()
    response = []
    for deal in deals:
        if origin and deal.origin != origin:
            continue
        if destination and deal.destination != destination:
            continue
        if max_price is not None and deal.price > max_price:
            continue
        response.append(deal)
    return response


@app.get("/auctions/lots")
def auction_lots(
    city: Optional[str] = Query(default=None),
    max_bid: Optional[float] = Query(default=None),
    session: Session = Depends(get_session),
):
    lots = session.exec(select(AuctionLot)).all()
    response = []
    for lot in lots:
        if city and lot.city.lower() != city.lower():
            continue
        if max_bid is not None and lot.min_bid > max_bid:
            continue
        response.append(lot)
    return response


# =========================
# Revenue and analytics
# =========================


@app.post("/affiliate/click/{offer_id}")
def register_click(
    offer_id: int,
    partner: str = "default_partner",
    user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    if not session.get(Offer, offer_id):
        raise HTTPException(status_code=404, detail="Offer not found")

    click = AffiliateClick(user_id=user.id, offer_id=offer_id, partner=partner)
    session.add(click)
    session.commit()
    session.refresh(click)
    return {"status": "tracked", "click_id": click.id}


@app.post("/billing/subscribe")
def subscribe(plan: str = "plus", user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    allowed = {"free", "plus", "pro", "family"}
    if plan not in allowed:
        raise HTTPException(status_code=400, detail=f"Invalid plan. Allowed: {sorted(allowed)}")

    # desativa assinaturas ativas antigas
    active = session.exec(select(Subscription).where(Subscription.user_id == user.id, Subscription.status == "active")).all()
    for item in active:
        item.status = "replaced"
        session.add(item)

    subscription = Subscription(user_id=user.id, plan=plan, status="active")
    session.add(subscription)
    session.commit()
    session.refresh(subscription)
    return subscription


@app.get("/analytics/summary")
def analytics_summary(session: Session = Depends(get_session)):
    offers_count = session.exec(select(func.count()).select_from(Offer)).one()
    active_offers = session.exec(select(func.count()).select_from(Offer).where(Offer.status == "active")).one()
    users_count = session.exec(select(func.count()).select_from(User)).one()
    clicks_count = session.exec(select(func.count()).select_from(AffiliateClick)).one()
    validations_ok = session.exec(
        select(func.count()).select_from(CouponValidation).where(CouponValidation.success == True)
    ).one()
    subscriptions_active = session.exec(
        select(func.count()).select_from(Subscription).where(Subscription.status == "active")
    ).one()

    return {
        "offers_total": offers_count,
        "offers_active": active_offers,
        "users_total": users_count,
        "affiliate_clicks_total": clicks_count,
        "coupon_validations_success": validations_ok,
        "subscriptions_active": subscriptions_active,
    }

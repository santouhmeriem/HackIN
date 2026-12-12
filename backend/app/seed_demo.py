from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker

from app.database import build_engine, create_tables
from app.models import (
    DistributionTransfer,
    ExportCandidate,
    Listing,
    Order,
    OrderStatus,
    Role,
    Season,
    SupplySnapshot,
    User,
)
from app.security import hash_password


DEMO_PASSWORD = "MizanDemo2026!"
DEMO_MANAGER_EMAIL = "manager.demo@mizan.dz"


def seed_demo_data(engine: Engine) -> bool:
    create_tables(engine)
    Session = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    with Session.begin() as db:
        if db.scalar(select(User.id).where(User.email == DEMO_MANAGER_EMAIL)) is not None:
            return False

        password_hash = hash_password(DEMO_PASSWORD)
        manager = User(
            full_name="Demo Government Manager",
            organization_name="Mizan Demo Ministry",
            wilaya_code=16,
            email=DEMO_MANAGER_EMAIL,
            password_hash=password_hash,
            role=Role.MANAGER,
        )
        amina = User(
            full_name="Amina Benali",
            organization_name="Ferme El Kheir",
            wilaya_code=19,
            email="farmer.amina@mizan.dz",
            password_hash=password_hash,
            role=Role.FARMER,
        )
        karim = User(
            full_name="Karim Bensaid",
            organization_name="Les Jardins d'Oran",
            wilaya_code=31,
            email="farmer.karim@mizan.dz",
            password_hash=password_hash,
            role=Role.FARMER,
        )
        nour = User(
            full_name="Nour Amrani",
            organization_name="Palmeraie Nour",
            wilaya_code=7,
            email="farmer.nour@mizan.dz",
            password_hash=password_hash,
            role=Role.FARMER,
        )
        buyer = User(
            full_name="Atlas Food Supply",
            organization_name="Atlas Food Supply",
            wilaya_code=16,
            email="buyer.demo@mizan.dz",
            password_hash=password_hash,
            role=Role.BUYER,
        )
        cooperative = User(
            full_name="National Food Cooperative",
            organization_name="National Food Cooperative",
            wilaya_code=16,
            email="cooperative.demo@mizan.dz",
            password_hash=password_hash,
            role=Role.BUYER,
        )
        db.add_all([manager, amina, karim, nour, buyer, cooperative])
        db.flush()

        today = date.today()
        wheat = Listing(
            farmer_id=amina.id,
            product="Durum wheat",
            category="Grains",
            harvest_date=today + timedelta(days=28),
            wilaya_code=19,
            quantity_tonnes=Decimal("120.000"),
            reserved_tonnes=Decimal("15.000"),
            price_dzd_per_kg=Decimal("85.00"),
            order_deadline=today + timedelta(days=35),
            notes="Cleaned grain, available in bulk.",
        )
        potatoes = Listing(
            farmer_id=karim.id,
            product="Spunta potatoes",
            category="Vegetables",
            harvest_date=today + timedelta(days=10),
            wilaya_code=31,
            quantity_tonnes=Decimal("45.000"),
            reserved_tonnes=Decimal("4.000"),
            price_dzd_per_kg=Decimal("60.00"),
            order_deadline=today + timedelta(days=14),
            notes="Fresh harvest, packed in 25 kg sacks.",
        )
        dates = Listing(
            farmer_id=nour.id,
            product="Deglet Noor dates",
            category="Fruits",
            harvest_date=today + timedelta(days=2),
            wilaya_code=7,
            quantity_tonnes=Decimal("19.000"),
            reserved_tonnes=Decimal("0.000"),
            price_dzd_per_kg=Decimal("420.00"),
            order_deadline=today + timedelta(days=10),
            notes="Premium dates from Biskra.",
        )
        db.add_all([wheat, potatoes, dates])
        db.flush()

        db.add_all(
            [
                Order(
                    listing_id=wheat.id,
                    buyer_id=buyer.id,
                    farmer_id=amina.id,
                    quantity_tonnes=Decimal("15.000"),
                    unit_price_dzd_per_kg=wheat.price_dzd_per_kg,
                    delivery_date=today + timedelta(days=40),
                    delivery_wilaya_code=16,
                    delivery_address="Wholesale market, Algiers",
                    status=OrderStatus.ACCEPTED,
                ),
                Order(
                    listing_id=wheat.id,
                    buyer_id=cooperative.id,
                    farmer_id=amina.id,
                    quantity_tonnes=Decimal("8.000"),
                    unit_price_dzd_per_kg=wheat.price_dzd_per_kg,
                    delivery_date=today + timedelta(days=42),
                    delivery_wilaya_code=16,
                    delivery_address="Central warehouse, Algiers",
                    status=OrderStatus.PENDING,
                ),
                Order(
                    listing_id=potatoes.id,
                    buyer_id=cooperative.id,
                    farmer_id=karim.id,
                    quantity_tonnes=Decimal("4.000"),
                    unit_price_dzd_per_kg=potatoes.price_dzd_per_kg,
                    delivery_date=today + timedelta(days=18),
                    delivery_wilaya_code=16,
                    delivery_address="Food distribution depot, Algiers",
                    status=OrderStatus.ACCEPTED,
                ),
                Order(
                    listing_id=dates.id,
                    buyer_id=buyer.id,
                    farmer_id=nour.id,
                    quantity_tonnes=Decimal("3.000"),
                    unit_price_dzd_per_kg=dates.price_dzd_per_kg,
                    delivery_date=today + timedelta(days=5),
                    delivery_wilaya_code=16,
                    delivery_address="Retail distribution center, Algiers",
                    status=OrderStatus.COMPLETED,
                ),
            ]
        )

        if today.month >= 9:
            season_start = date(today.year, 9, 1)
            season_end = date(today.year + 1, 8, 31)
        else:
            season_start = date(today.year - 1, 9, 1)
            season_end = date(today.year, 8, 31)
        season = Season(
            name=f"{season_start.year}-{season_end.year} Demo Season",
            start_date=season_start,
            end_date=season_end,
            is_active=True,
            created_by=manager.id,
        )
        db.add(season)
        db.flush()

        db.add_all(
            [
                SupplySnapshot(
                    season_id=season.id,
                    region="Setif",
                    commodity="Wheat",
                    production_tonnes=Decimal("125000"),
                    available_stock_tonnes=Decimal("42000"),
                    domestic_demand_tonnes=Decimal("35000"),
                    strategic_reserves_tonnes=Decimal("7000"),
                    sales_tonnes=Decimal("11000"),
                    distributed_tonnes=Decimal("2500"),
                ),
                SupplySnapshot(
                    season_id=season.id,
                    region="Oran",
                    commodity="Wheat",
                    production_tonnes=Decimal("80000"),
                    available_stock_tonnes=Decimal("18000"),
                    domestic_demand_tonnes=Decimal("24000"),
                    strategic_reserves_tonnes=Decimal("5000"),
                    sales_tonnes=Decimal("6200"),
                    distributed_tonnes=Decimal("1800"),
                ),
                SupplySnapshot(
                    season_id=season.id,
                    region="Biskra",
                    commodity="Dates",
                    production_tonnes=Decimal("58000"),
                    available_stock_tonnes=Decimal("20000"),
                    domestic_demand_tonnes=Decimal("12000"),
                    strategic_reserves_tonnes=Decimal("2000"),
                    sales_tonnes=Decimal("5400"),
                    distributed_tonnes=Decimal("900"),
                ),
                SupplySnapshot(
                    season_id=season.id,
                    region="Batna",
                    commodity="Potatoes",
                    production_tonnes=Decimal("46000"),
                    available_stock_tonnes=Decimal("8000"),
                    domestic_demand_tonnes=Decimal("13000"),
                    strategic_reserves_tonnes=Decimal("3000"),
                    sales_tonnes=Decimal("3100"),
                    distributed_tonnes=Decimal("600"),
                ),
            ]
        )
        db.add(
            DistributionTransfer(
                commodity="Wheat",
                source_region="Setif",
                target_region="Oran",
                quantity_tonnes=Decimal("2500"),
                rationale="Respond to a regional supply gap",
                explanation="Route part of the Setif surplus to support demand in Oran.",
                created_by=manager.id,
            )
        )
        db.add(
            ExportCandidate(
                commodity="Deglet Noor dates",
                region="Biskra",
                quantity_tonnes=Decimal("500"),
                created_by=manager.id,
            )
        )

    return True


def main() -> None:
    if seed_demo_data(build_engine()):
        print("Inserted demo records into the configured Mizan database.")
    else:
        print("Demo records already exist; the database was left unchanged.")
    print(f"Demo login password: {DEMO_PASSWORD}")
    print("Manager: manager.demo@mizan.dz")
    print("Farmers: farmer.amina@mizan.dz, farmer.karim@mizan.dz, farmer.nour@mizan.dz")
    print("Buyers: buyer.demo@mizan.dz, cooperative.demo@mizan.dz")


if __name__ == "__main__":
    main()

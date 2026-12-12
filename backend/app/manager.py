from collections import defaultdict
from datetime import datetime, time, timedelta, timezone
from decimal import Decimal
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, update

from app.dependencies import CurrentUser, DatabaseSession, require_roles
from app.models import (
    DistributionTransfer,
    ExportCandidate,
    ExportStatus,
    Order,
    OrderStatus,
    Role,
    ReviewStatus,
    Season,
    SupplySnapshot,
)
from app.schemas import (
    ExportCandidateCreate,
    ExportCandidateRead,
    ExportDecision,
    SeasonCreate,
    SeasonRead,
    SupplySnapshotCreate,
    SupplySnapshotRead,
    TransferCreate,
    TransferDecision,
    TransferRead,
)


router = APIRouter(
    prefix="/api/manager",
    tags=["government management"],
    dependencies=[Depends(require_roles(Role.MANAGER))],
)
ManagerUser = Annotated[CurrentUser, Depends(require_roles(Role.MANAGER))]


@router.get("/seasons", response_model=list[SeasonRead])
def list_seasons(db: DatabaseSession) -> list[Season]:
    return list(db.scalars(select(Season).order_by(Season.start_date.desc())).all())


@router.post("/seasons", response_model=SeasonRead, status_code=status.HTTP_201_CREATED)
def create_season(
    payload: SeasonCreate,
    db: DatabaseSession,
    manager: ManagerUser,
) -> Season:
    if db.scalar(select(Season).where(Season.name == payload.name.strip())) is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="A season with this name already exists")
    if payload.is_active:
        db.execute(update(Season).values(is_active=False))
    season = Season(
        name=payload.name.strip(),
        start_date=payload.start_date,
        end_date=payload.end_date,
        is_active=payload.is_active,
        created_by=manager.id,
    )
    db.add(season)
    db.commit()
    db.refresh(season)
    return season


@router.post("/snapshots", response_model=SupplySnapshotRead, status_code=status.HTTP_201_CREATED)
def create_supply_snapshot(
    payload: SupplySnapshotCreate,
    db: DatabaseSession,
) -> SupplySnapshot:
    if db.get(Season, payload.season_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Season not found")
    duplicate = db.scalar(
        select(SupplySnapshot).where(
            SupplySnapshot.season_id == payload.season_id,
            SupplySnapshot.region == payload.region.strip(),
            SupplySnapshot.commodity == payload.commodity.strip(),
        )
    )
    if duplicate is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A snapshot already exists for this season, region, and commodity",
        )
    snapshot = SupplySnapshot(
        **payload.model_dump(exclude={"region", "commodity"}),
        region=payload.region.strip(),
        commodity=payload.commodity.strip(),
    )
    db.add(snapshot)
    db.commit()
    db.refresh(snapshot)
    return snapshot


@router.get("/snapshots", response_model=list[SupplySnapshotRead])
def list_supply_snapshots(
    db: DatabaseSession,
    season_id: Annotated[UUID | None, Query()] = None,
) -> list[SupplySnapshot]:
    query = select(SupplySnapshot).order_by(SupplySnapshot.region, SupplySnapshot.commodity)
    if season_id is not None:
        query = query.where(SupplySnapshot.season_id == season_id)
    return list(db.scalars(query).all())


@router.get("/dashboard")
def read_dashboard(
    db: DatabaseSession,
    season_id: Annotated[UUID | None, Query()] = None,
) -> dict:
    if season_id is not None:
        season = db.get(Season, season_id)
    else:
        season = db.scalar(
            select(Season).where(Season.is_active.is_(True)).order_by(Season.start_date.desc()).limit(1)
        )
        if season is None:
            season = db.scalar(select(Season).order_by(Season.start_date.desc()).limit(1))
    if season is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Create a season before viewing the dashboard")

    snapshots = db.scalars(select(SupplySnapshot).where(SupplySnapshot.season_id == season.id)).all()
    region_totals: dict[str, dict[str, Decimal]] = defaultdict(
        lambda: {"stock": Decimal("0"), "demand": Decimal("0")}
    )
    commodity_totals: dict[str, dict[str, Decimal]] = defaultdict(
        lambda: {"stock": Decimal("0"), "demand": Decimal("0")}
    )
    totals = {
        "production": Decimal("0"),
        "stock": Decimal("0"),
        "demand": Decimal("0"),
        "reserves": Decimal("0"),
        "sales": Decimal("0"),
        "distributed": Decimal("0"),
    }

    for snapshot in snapshots:
        stock = snapshot.available_stock_tonnes
        demand = snapshot.domestic_demand_tonnes
        region_totals[snapshot.region]["stock"] += stock
        region_totals[snapshot.region]["demand"] += demand
        commodity_totals[snapshot.commodity]["stock"] += stock
        commodity_totals[snapshot.commodity]["demand"] += demand
        totals["production"] += snapshot.production_tonnes
        totals["stock"] += stock
        totals["demand"] += demand
        totals["reserves"] += snapshot.strategic_reserves_tonnes
        totals["sales"] += snapshot.sales_tonnes
        totals["distributed"] += snapshot.distributed_tonnes

    regions = []
    for name, amounts in sorted(region_totals.items()):
        demand = amounts["demand"]
        coverage = float(amounts["stock"] / demand * 100) if demand else 0
        classification = "shortage" if coverage < 90 else "surplus" if coverage >= 100 else "near_target"
        regions.append({
            "name": name,
            "available_stock_tonnes": float(amounts["stock"]),
            "domestic_demand_tonnes": float(demand),
            "coverage_percent": round(coverage, 2),
            "classification": classification,
        })

    commodities = [
        {
            "name": name,
            "available_stock_tonnes": float(amounts["stock"]),
            "domestic_demand_tonnes": float(amounts["demand"]),
        }
        for name, amounts in sorted(commodity_totals.items())
    ]
    exportable = max(totals["stock"] - totals["demand"] - totals["reserves"], Decimal("0"))

    completed_orders = db.scalars(
        select(Order).where(
            Order.status == OrderStatus.COMPLETED,
            Order.created_at >= datetime.combine(season.start_date, time.min, tzinfo=timezone.utc),
            Order.created_at < datetime.combine(
                season.end_date + timedelta(days=1),
                time.min,
                tzinfo=timezone.utc,
            ),
        )
    ).all()
    return {
        "season": SeasonRead.model_validate(season).model_dump(mode="json"),
        "totals_tonnes": {
            "production": float(totals["production"]),
            "available_stock": float(totals["stock"]),
            "domestic_demand": float(totals["demand"]),
            "strategic_reserves": float(totals["reserves"]),
            "exportable_surplus": float(exportable),
            "sales": float(totals["sales"]),
            "distributed": float(totals["distributed"]),
        },
        "regions": regions,
        "commodities": commodities,
        "completed_marketplace_orders": len(completed_orders),
    }


@router.post("/transfers", response_model=TransferRead, status_code=status.HTTP_201_CREATED)
def create_transfer(
    payload: TransferCreate,
    db: DatabaseSession,
    manager: ManagerUser,
) -> DistributionTransfer:
    transfer = DistributionTransfer(**payload.model_dump(), created_by=manager.id)
    db.add(transfer)
    db.commit()
    db.refresh(transfer)
    return transfer


@router.get("/transfers", response_model=list[TransferRead])
def list_transfers(db: DatabaseSession) -> list[DistributionTransfer]:
    return list(db.scalars(select(DistributionTransfer).order_by(DistributionTransfer.created_at.desc())).all())


@router.patch("/transfers/{transfer_id}/decision", response_model=TransferRead)
def decide_transfer(
    transfer_id: UUID,
    payload: TransferDecision,
    db: DatabaseSession,
    manager: ManagerUser,
) -> DistributionTransfer:
    transfer = db.get(DistributionTransfer, transfer_id)
    if transfer is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transfer not found")
    if transfer.status != ReviewStatus.PENDING:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Only pending transfers can be decided")
    changed = db.execute(
        update(DistributionTransfer)
        .where(DistributionTransfer.id == transfer_id, DistributionTransfer.status == ReviewStatus.PENDING)
        .values(status=payload.status, decision_note=payload.decision_note, reviewed_by=manager.id)
    )
    if changed.rowcount != 1:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Transfer has already been decided")
    db.commit()
    db.refresh(transfer)
    return transfer


@router.post("/export-candidates", response_model=ExportCandidateRead, status_code=status.HTTP_201_CREATED)
def create_export_candidate(
    payload: ExportCandidateCreate,
    db: DatabaseSession,
    manager: ManagerUser,
) -> ExportCandidate:
    candidate = ExportCandidate(
        commodity=payload.commodity.strip(),
        region=payload.region.strip(),
        quantity_tonnes=payload.quantity_tonnes,
        created_by=manager.id,
    )
    db.add(candidate)
    db.commit()
    db.refresh(candidate)
    return candidate


@router.get("/export-candidates", response_model=list[ExportCandidateRead])
def list_export_candidates(db: DatabaseSession) -> list[ExportCandidate]:
    return list(db.scalars(select(ExportCandidate).order_by(ExportCandidate.created_at.desc())).all())


@router.patch("/export-candidates/{candidate_id}/decision", response_model=ExportCandidateRead)
def decide_export_candidate(
    candidate_id: UUID,
    payload: ExportDecision,
    db: DatabaseSession,
    manager: ManagerUser,
) -> ExportCandidate:
    candidate = db.get(ExportCandidate, candidate_id)
    if candidate is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Export candidate not found")
    if candidate.status != ExportStatus.PENDING:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Only pending export candidates can be decided")
    changed = db.execute(
        update(ExportCandidate)
        .where(ExportCandidate.id == candidate_id, ExportCandidate.status == ExportStatus.PENDING)
        .values(status=payload.status, decision_note=payload.decision_note, reviewed_by=manager.id)
    )
    if changed.rowcount != 1:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Export candidate has already been decided")
    db.commit()
    db.refresh(candidate)
    return candidate

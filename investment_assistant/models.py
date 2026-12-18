"""Domain models, constants, and exceptions for the Financial Investment Assistant."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List


class InvestmentAssistantError(Exception):
    """Base exception for all Financial Investment Assistant errors."""


class ValidationError(InvestmentAssistantError, ValueError):
    """Raised when input arguments fail domain validation rules."""


class InsufficientFundsError(InvestmentAssistantError, ValueError):
    """Raised when available cash cannot cover an order or withdrawal."""


class InsufficientHoldingsError(InvestmentAssistantError, ValueError):
    """Raised when selling or splitting more shares than currently held."""


class StorageError(InvestmentAssistantError, RuntimeError):
    """Raised when application state cannot be persisted or restored."""


RISK_CATEGORIES = (
    "CONSERVATIVE",
    "MODERATE",
    "BALANCED",
    "GROWTH",
    "AGGRESSIVE",
)

ASSET_CLASSES = (
    "equities",
    "bonds",
    "cash",
    "real_estate",
    "commodities",
)

LIFE_EVENTS = (
    "MARRIAGE",
    "CHILD",
    "JOB_LOSS",
    "RETIREMENT_NEAR",
    "WINDFALL",
)

SHOCK_SCENARIOS = (
    "MARKET_CRASH",
    "RATE_HIKE",
    "INFLATION_SURGE",
    "STAGFLATION",
)

ACCOUNT_WRAPPERS = ("TAXABLE", "ISA", "PENSION")


@dataclass
class InvestmentGoal:
    """Represents a financial goal for an investor."""

    goal_id: str
    name: str
    target_amount: float
    current_saved: float
    monthly_contribution: float
    horizon_years: int
    expected_annual_return: float
    inflation_rate: float = 0.025
    priority: str = "MEDIUM"

    def to_dict(self) -> Dict[str, Any]:
        """Serialize goal to a JSON-compatible dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "InvestmentGoal":
        """Reconstruct an InvestmentGoal from a dictionary."""
        return cls(
            goal_id=str(data["goal_id"]),
            name=str(data["name"]),
            target_amount=float(data["target_amount"]),
            current_saved=float(data["current_saved"]),
            monthly_contribution=float(data["monthly_contribution"]),
            horizon_years=int(data["horizon_years"]),
            expected_annual_return=float(data["expected_annual_return"]),
            inflation_rate=float(data.get("inflation_rate", 0.025)),
            priority=str(data.get("priority", "MEDIUM")),
        )


@dataclass
class InvestorProfile:
    """Represents an investor's financial profile and risk metadata."""

    investor_id: str
    name: str
    age: int
    annual_income: float
    monthly_expenses: float
    liquid_savings: float
    dependents: int
    employment_type: str = "SALARIED"
    investor_tier: str = "RETAIL"
    risk_score: int = 50
    risk_category: str = "BALANCED"
    knowledge_level: str = "INTERMEDIATE"
    goals: List[InvestmentGoal] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serialize investor profile to a JSON-compatible dictionary."""
        payload = asdict(self)
        payload["goals"] = [g.to_dict() for g in self.goals]
        return payload

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "InvestorProfile":
        """Reconstruct an InvestorProfile from a dictionary."""
        goals = [InvestmentGoal.from_dict(g) for g in data.get("goals", [])]
        return cls(
            investor_id=str(data["investor_id"]),
            name=str(data["name"]),
            age=int(data["age"]),
            annual_income=float(data["annual_income"]),
            monthly_expenses=float(data["monthly_expenses"]),
            liquid_savings=float(data["liquid_savings"]),
            dependents=int(data["dependents"]),
            employment_type=str(data.get("employment_type", "SALARIED")),
            investor_tier=str(data.get("investor_tier", "RETAIL")),
            risk_score=int(data.get("risk_score", 50)),
            risk_category=str(data.get("risk_category", "BALANCED")),
            knowledge_level=str(data.get("knowledge_level", "INTERMEDIATE")),
            goals=goals,
        )


@dataclass
class Holding:
    """Represents a single asset holding within a portfolio."""

    ticker: str
    asset_class: str
    quantity: float
    average_cost: float
    sector: str = "GENERAL"
    currency: str = "GBP"
    holding_days: int = 0
    wrapper: str = "TAXABLE"

    def to_dict(self) -> Dict[str, Any]:
        """Serialize holding to a JSON-compatible dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Holding":
        """Reconstruct a Holding from a dictionary."""
        return cls(
            ticker=str(data["ticker"]),
            asset_class=str(data["asset_class"]),
            quantity=float(data["quantity"]),
            average_cost=float(data["average_cost"]),
            sector=str(data.get("sector", "GENERAL")),
            currency=str(data.get("currency", "GBP")),
            holding_days=int(data.get("holding_days", 0)),
            wrapper=str(data.get("wrapper", "TAXABLE")),
        )


@dataclass
class Transaction:
    """Represents an executed portfolio transaction."""

    tx_id: str
    tx_type: str
    ticker: str
    quantity: float
    price: float
    fee: float
    realized_pnl: float = 0.0
    notes: str = ""

    def to_dict(self) -> Dict[str, Any]:
        """Serialize transaction to a JSON-compatible dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Transaction":
        """Reconstruct a Transaction from a dictionary."""
        return cls(
            tx_id=str(data["tx_id"]),
            tx_type=str(data["tx_type"]),
            ticker=str(data["ticker"]),
            quantity=float(data["quantity"]),
            price=float(data["price"]),
            fee=float(data["fee"]),
            realized_pnl=float(data.get("realized_pnl", 0.0)),
            notes=str(data.get("notes", "")),
        )


@dataclass
class Portfolio:
    """Represents an investment portfolio containing cash, holdings, and target weights."""

    portfolio_id: str
    owner_id: str
    name: str
    currency: str
    cash_balance: float
    target_allocation: Dict[str, float]
    fee_tier: str = "STANDARD"
    holdings: Dict[str, Holding] = field(default_factory=dict)
    transactions: List[Transaction] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serialize portfolio to a JSON-compatible dictionary."""
        return {
            "portfolio_id": self.portfolio_id,
            "owner_id": self.owner_id,
            "name": self.name,
            "currency": self.currency,
            "cash_balance": self.cash_balance,
            "target_allocation": dict(self.target_allocation),
            "fee_tier": self.fee_tier,
            "holdings": {k: v.to_dict() for k, v in self.holdings.items()},
            "transactions": [t.to_dict() for t in self.transactions],
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Portfolio":
        """Reconstruct a Portfolio from a dictionary."""
        holdings = {
            k: Holding.from_dict(v) for k, v in data.get("holdings", {}).items()
        }
        transactions = [
            Transaction.from_dict(t) for t in data.get("transactions", [])
        ]
        return cls(
            portfolio_id=str(data["portfolio_id"]),
            owner_id=str(data["owner_id"]),
            name=str(data["name"]),
            currency=str(data["currency"]),
            cash_balance=float(data["cash_balance"]),
            target_allocation={
                str(k): float(v)
                for k, v in data.get("target_allocation", {}).items()
            },
            fee_tier=str(data.get("fee_tier", "STANDARD")),
            holdings=holdings,
            transactions=transactions,
        )


@dataclass
class MarketAlert:
    """Represents a generated advisory or threshold alert."""

    alert_id: str
    category: str
    severity: str
    ticker: str
    message: str

    def to_dict(self) -> Dict[str, Any]:
        """Serialize alert to a JSON-compatible dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MarketAlert":
        """Reconstruct a MarketAlert from a dictionary."""
        return cls(
            alert_id=str(data["alert_id"]),
            category=str(data["category"]),
            severity=str(data["severity"]),
            ticker=str(data["ticker"]),
            message=str(data["message"]),
        )


@dataclass
class ApplicationState:
    """Top-level serializable container for the entire assistant state."""

    schema_version: str = "1.0"
    investors: Dict[str, InvestorProfile] = field(default_factory=dict)
    portfolios: Dict[str, Portfolio] = field(default_factory=dict)
    market_prices: Dict[str, float] = field(default_factory=dict)
    alerts: List[MarketAlert] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serialize full application state to a JSON-compatible dictionary."""
        return {
            "schema_version": self.schema_version,
            "investors": {k: v.to_dict() for k, v in self.investors.items()},
            "portfolios": {k: v.to_dict() for k, v in self.portfolios.items()},
            "market_prices": dict(self.market_prices),
            "alerts": [a.to_dict() for a in self.alerts],
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ApplicationState":
        """Reconstruct ApplicationState from a dictionary."""
        return cls(
            schema_version=str(data.get("schema_version", "1.0")),
            investors={
                k: InvestorProfile.from_dict(v)
                for k, v in data.get("investors", {}).items()
            },
            portfolios={
                k: Portfolio.from_dict(v)
                for k, v in data.get("portfolios", {}).items()
            },
            market_prices={
                str(k): float(v)
                for k, v in data.get("market_prices", {}).items()
            },
            alerts=[MarketAlert.from_dict(a) for a in data.get("alerts", [])],
        )

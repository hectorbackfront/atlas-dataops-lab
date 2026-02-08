from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Iterable, List, Optional


TIME_FORMAT = "%H:%M"
DATE_FORMAT = "%Y-%m-%d"


def parse_time_to_minutes(value: str) -> int:
    parsed = datetime.strptime(value, TIME_FORMAT)
    return parsed.hour * 60 + parsed.minute


@dataclass(frozen=True)
class WorkSession:
    start: str
    end: str

    def worked_minutes(self) -> int:
        start_minutes = parse_time_to_minutes(self.start)
        end_minutes = parse_time_to_minutes(self.end)
        if end_minutes < start_minutes:
            raise ValueError("Hora final não pode ser menor que a hora inicial.")
        return end_minutes - start_minutes


@dataclass
class WorkdayRecord:
    date: str
    expected_minutes: int
    sessions: List[WorkSession] = field(default_factory=list)

    def worked_minutes(self) -> int:
        return sum(session.worked_minutes() for session in self.sessions)


@dataclass
class PayrollSummary:
    expected_minutes: int
    worked_minutes: int
    missing_minutes: int
    extra_minutes: int
    minute_rate: float
    discount_amount: float
    extra_amount: float
    total_amount: float


@dataclass
class Timesheet:
    records: List[WorkdayRecord]

    def expected_minutes(self) -> int:
        return sum(record.expected_minutes for record in self.records)

    def worked_minutes(self) -> int:
        return sum(record.worked_minutes() for record in self.records)

    def calculate_summary(
        self,
        monthly_salary: float,
        overtime_multiplier: float = 1.5,
        monthly_expected_minutes: Optional[int] = None,
    ) -> PayrollSummary:
        expected_minutes = (
            monthly_expected_minutes
            if monthly_expected_minutes is not None
            else self.expected_minutes()
        )
        if expected_minutes <= 0:
            raise ValueError("Minutos esperados do mês precisam ser maiores que zero.")

        worked_minutes = self.worked_minutes()
        balance_minutes = worked_minutes - expected_minutes
        missing_minutes = max(0, -balance_minutes)
        extra_minutes = max(0, balance_minutes)

        minute_rate = monthly_salary / expected_minutes
        discount_amount = missing_minutes * minute_rate
        extra_amount = extra_minutes * minute_rate * overtime_multiplier
        total_amount = monthly_salary - discount_amount + extra_amount

        return PayrollSummary(
            expected_minutes=expected_minutes,
            worked_minutes=worked_minutes,
            missing_minutes=missing_minutes,
            extra_minutes=extra_minutes,
            minute_rate=minute_rate,
            discount_amount=discount_amount,
            extra_amount=extra_amount,
            total_amount=total_amount,
        )


@dataclass
class TimesheetInput:
    monthly_salary: float
    overtime_multiplier: float
    records: List[WorkdayRecord]
    monthly_expected_minutes: Optional[int] = None


def build_timesheet_input(payload: dict) -> TimesheetInput:
    records = []
    for record in payload.get("records", []):
        sessions = [WorkSession(**session) for session in record.get("sessions", [])]
        records.append(
            WorkdayRecord(
                date=record["date"],
                expected_minutes=record["expected_minutes"],
                sessions=sessions,
            )
        )

    return TimesheetInput(
        monthly_salary=payload["monthly_salary"],
        overtime_multiplier=payload.get("overtime_multiplier", 1.5),
        records=records,
        monthly_expected_minutes=payload.get("monthly_expected_minutes"),
    )


def summarize_timesheet(payload: dict) -> PayrollSummary:
    parsed = build_timesheet_input(payload)
    timesheet = Timesheet(parsed.records)
    return timesheet.calculate_summary(
        monthly_salary=parsed.monthly_salary,
        overtime_multiplier=parsed.overtime_multiplier,
        monthly_expected_minutes=parsed.monthly_expected_minutes,
    )


def format_minutes(minutes: int) -> str:
    hours, remaining = divmod(minutes, 60)
    return f"{hours}h{remaining:02d}m"


def format_summary(summary: PayrollSummary) -> str:
    return "\n".join(
        [
            "Resumo de pagamento:",
            f"- Minutos esperados: {summary.expected_minutes} ({format_minutes(summary.expected_minutes)})",
            f"- Minutos trabalhados: {summary.worked_minutes} ({format_minutes(summary.worked_minutes)})",
            f"- Minutos faltantes: {summary.missing_minutes} ({format_minutes(summary.missing_minutes)})",
            f"- Minutos extras: {summary.extra_minutes} ({format_minutes(summary.extra_minutes)})",
            f"- Valor por minuto: R$ {summary.minute_rate:,.4f}",
            f"- Desconto por faltas: R$ {summary.discount_amount:,.2f}",
            f"- Extra horas: R$ {summary.extra_amount:,.2f}",
            f"- Total a receber: R$ {summary.total_amount:,.2f}",
        ]
    )


def read_json_file(path: str) -> dict:
    import json

    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def main(argv: Optional[Iterable[str]] = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(
        description="Calcula valores de pagamento com base em registros de ponto."
    )
    parser.add_argument(
        "input",
        help="Arquivo JSON com salário, registros e parâmetros adicionais.",
    )
    args = parser.parse_args(argv)

    payload = read_json_file(args.input)
    summary = summarize_timesheet(payload)
    print(format_summary(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

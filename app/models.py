from datetime import date, datetime
from decimal import Decimal
from flask_login import UserMixin
from sqlalchemy import ForeignKey, Numeric, String, UniqueConstraint, false, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from werkzeug.security import check_password_hash, generate_password_hash
from .extensions import db


class Uzytkownik(db.Model, UserMixin):
    __tablename__ = "uzytkownik"

    id: Mapped[int] = mapped_column(primary_key=True)
    login: Mapped[str] = mapped_column(String(60), unique=True)
    skrot_hasla: Mapped[str] = mapped_column(String(255))
    rola: Mapped[str] = mapped_column(String(20), default="analityk")
    aktywne: Mapped[bool] = mapped_column(default=True)

    raporty: Mapped[list["Raport"]] = relationship(back_populates="autor")

    def ustaw_haslo(self, haslo):
        self.skrot_hasla = generate_password_hash(haslo)

    def sprawdz_haslo(self, haslo):
        return check_password_hash(self.skrot_hasla, haslo)

    @property
    def is_active(self):
        return self.aktywne

    def ma_role(self, *role):
        return self.rola in role

    def __repr__(self):
        return f"<Uzytkownik {self.login} ({self.rola})>"


class Raport(db.Model):
    __tablename__ = "raport"
    __table_args__ = (
        UniqueConstraint("rok", "region", name="uq_raport_rok_region"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    rok: Mapped[int] = mapped_column(index=True)
    region: Mapped[str] = mapped_column(String(2))
    utworzono: Mapped[datetime] = mapped_column(server_default=func.now())
    uwagi: Mapped[str | None] = mapped_column(nullable=True)
    szczegoly: Mapped[bool] = mapped_column(server_default=false())
    autor_id: Mapped[int | None] = mapped_column(
        ForeignKey("uzytkownik.id", name="fk_raport_autor_id_uzytkownik"),
        nullable=True,
    )

    autor: Mapped[Uzytkownik | None] = relationship(back_populates="raporty")
    zamowienia: Mapped[list["Zamowienie"]] = relationship(back_populates="raport")

    def __repr__(self):
        return f"<Raport {self.rok} {self.region}>"

class Zamowienie(db.Model):
    __tablename__ = "zamowienie"

    id: Mapped[int] = mapped_column(primary_key=True)
    data: Mapped[date] = mapped_column(index=True)
    region: Mapped[str] = mapped_column(String(2), index=True)
    przychod: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    koszt: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    raport_id: Mapped[int | None] = mapped_column(ForeignKey("raport.id"), nullable=True)

    raport: Mapped[Raport | None] = relationship(back_populates="zamowienia")

    def __repr__(self):
        return f"<Zamowienie {self.data} {self.region} {self.przychod}>"
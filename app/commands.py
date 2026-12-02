import click
from .extensions import db
from .models import Uzytkownik
from .services import wczytaj_zbior

MIN_DLUGOSC_HASLA = 12
DOZWOLONE_ROLE = ("czytelnik", "analityk", "kierownik")


def zarejestruj_polecenia(app):
    @app.cli.command("load-orders")
    def load_orders():
        with open(app.config["SCIEZKA_DANYCH"], "rb") as plik:
            liczba = wczytaj_zbior(plik)
        click.echo(f"Wczytano {liczba} zamówień")

    @app.cli.command("create-user")
    @click.argument("login")
    @click.option(
        "--role",
        type=click.Choice(DOZWOLONE_ROLE),
        default="analityk",
        show_default=True,
    )
    @click.password_option()
    def create_user(login, role, password):
        if len(password) < MIN_DLUGOSC_HASLA:
            raise click.ClickException("Hasło musi mieć co najmniej 12 znaków")

        istniejacy = db.session.scalar(
            db.select(Uzytkownik).where(Uzytkownik.login == login)
        )
        if istniejacy is not None:
            raise click.ClickException(f"Konto {login} już istnieje")

        konto = Uzytkownik(login=login, rola=role)
        konto.ustaw_haslo(password)
        db.session.add(konto)
        db.session.commit()
        click.echo(f"Utworzono konto {login} ({role})")
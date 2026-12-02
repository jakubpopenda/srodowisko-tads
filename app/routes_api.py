from flask import Blueprint, request, abort, jsonify, current_app
from .services import policz_wskazniki, dostepne_regiony, raporty_roku
from .validators import parametr_int
from .decorators import wymagany_parametr
from decimal import Decimal
from flask_login import login_required

api_bp = Blueprint("api", __name__)

@api_bp.get("/kpi")
@login_required
def api_kpi():
    region = request.args.get("region")
    regiony = dostepne_regiony()

    if region is not None and region not in regiony:
        abort(404, description=f"Nieznany region: {region}")

    dane = policz_wskazniki(region)
    return jsonify(_jako_liczby(dane))

@api_bp.get("/raporty")
@login_required
@wymagany_parametr("rok")
def raporty():
    rok = parametr_int("rok", 2020, 2030)
    raporty_lista = raporty_roku(rok)
    return jsonify(rok=rok, raporty=raporty_lista)

def _jako_liczby(slownik):
    return {k: float(v) if isinstance(v, Decimal) else v for k, v in slownik.items()}
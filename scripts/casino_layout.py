#!/usr/bin/env python3
"""New layout for the seven casino fichas. Facts stay those already published."""

from __future__ import annotations

import html

WARN_URL = "https://www.gov.br/saude/pt-br/assuntos/saude-de-a-a-z/s/saude-mental/nao-aposte-sua-saude"
WARN_TEXT = (
    "Atención (25 nov 2026): el Ministerio de Salud de Brasil indica que la "
    "MP 1.394/2026 prohíbe casinos y apuestas online en todo el país. "
    "Si el Congreso no la aprueba, pierde efecto el 4 de marzo de 2027, según BNLData."
)
BNLDATA = "https://bnldata.com.br/e-oficial-mp-das-bets-fica-para-2027-e-cai-no-colo-do-novo-congresso/"
CHILE_LEY = (
    "Desde el 24 de diciembre de 2026, la Ley 21.866 prohíbe explotar en Chile "
    "plataformas de apuestas en línea sin autorización de una ley chilena."
)
OFFSHORE = "Una licencia offshore no es una licencia local de tu país."
LAW = "Revisar la ley local es responsabilidad tuya. +18."
MX_PAGE = "/paises/mexico/"
CO_PAGE = "/paises/colombia/"
CL_PAGE = "/paises/chile/"
PE_PAGE = "/paises/peru/"
COUNTRY_PAGES = {
    "México": MX_PAGE,
    "Colombia": CO_PAGE,
    "Chile": CL_PAGE,
    "Perú": PE_PAGE,
}


def e(text: str) -> str:
    return html.escape(text, quote=True)


def countries(text: str, *names: str) -> str:
    """Keep the published wording and link the first mention of each country."""
    escaped = e(text)
    for name in names:
        href = COUNTRY_PAGES[name]
        if name not in escaped:
            raise ValueError(f"expected {name} in {text!r}")
        escaped = escaped.replace(name, f'<a href="{href}">{name}</a>', 1)
    return escaped


def mx(text: str) -> str:
    """Keep the published wording and link the first México to the country page."""
    return countries(text, "México")


def a(href: str, label: str) -> str:
    return f'<a href="{e(href)}" target="_blank" rel="noopener">{e(label)}</a>'


def warn() -> str:
    return f'<p><a href="{WARN_URL}" target="_blank" rel="noopener">{e(WARN_TEXT)}</a></p>'


# Newest reading or promo date already published on each ficha.
UPDATED = {
    "rainbet": "2026-12-23",
    "shuffle": "2026-12-25",
    "stake": "2026-12-25",
    "cloudbet": "2026-12-25",
    "roobet": "2026-12-25",
    "duelbits": "2026-12-25",
    "goated": "2026-12-25",
}

CGA_PDF = "https://gamingcontrol.spin-cdn.com/media/license_registry/20261223_20261223_ogl_registry.pdf"
ANJOUAN = "https://anjouangaming.com/license-register/"
ASSESS_NOTE = (
    'El registro no explica qué significa "en evaluación". '
    'Para las licencias vencidas usa otro estado, "Expired".'
)

# Same license block on the seven fichas. Expiry dates stay in "Más detalles".
LICENSES = {
    "stake": {
        "href": "https://cga.cw/register/verify/OGL/2024/1451/0918",
        "line": "Licencia de Curazao: en evaluación, según el registro del regulador (consultado el 24 dic 2026).",
        "who": "Medium Rare N.V. (145353), OGL/2024/1451/0918",
        "note": ASSESS_NOTE,
    },
    "cloudbet": {
        "href": "https://cga.cw/register/verify/OGL/2024/328/0599",
        "line": "Licencia de Curazao: en evaluación, según el registro del regulador (consultado el 24 dic 2026).",
        "who": "Halcyon Super Holdings B.V. (148526), OGL/2024/328/0599",
        "note": ASSESS_NOTE,
    },
    "duelbits": {
        "href": "https://cga.cw/register/verify/OGL/2024/1507/0838",
        "line": "Licencia de Curazao: en evaluación, según el registro del regulador (consultado el 24 dic 2026).",
        "who": "Liquid Entertainment N.V. (153298), OGL/2024/1507/0838",
        "note": ASSESS_NOTE,
    },
    "shuffle": {
        "href": "https://cga.cw/register/verify/OGL/2024/1337/0628",
        "line": "Licencia de Curazao: otorgada, según el registro del regulador (consultado el 24 dic 2026).",
        "who": "Natural Nine B.V. (160998), OGL/2024/1337/0628",
    },
    "roobet": {
        "href": "https://cga.cw/register/verify/OGL/2024/687/0427",
        "line": "Licencia de Curazao: otorgada, según el registro del regulador (consultado el 24 dic 2026).",
        "who": "Raw Entertainment B.V. (157205), OGL/2024/687/0427",
    },
    "rainbet": {
        "href": ANJOUAN,
        "line": "Licencia de Anjouan: válida, según el registro del regulador (consultado el 24 dic 2026).",
        "who": "Rain Group Ltd (16077), ALSI-152406029-FI2",
    },
    "goated": {
        "href": ANJOUAN,
        "line": "Licencia de Anjouan: válida, según el registro del regulador (consultado el 24 dic 2026).",
        "who": "Mirai Kaze Ltd (16180), ALSI-202411063-FI2",
    },
}

# Visible h1. Rainbet and Cloudbet keep the current published h1.
H1 = {
    "rainbet": "Rainbet: bono de bienvenida, retiros y KYC",
    "shuffle": "Shuffle: rakeback, retiros y documentos",
    "stake": "Stake: rakeback, retiros y documentos",
    "cloudbet": "Bono Cloudbet: qué incluye y qué no",
    "roobet": "Roobet: rakeback, retiros y documentos",
    "duelbits": "Duelbits: rakeback, retiros y documentos",
    "goated": "Goated: bono, retiros y documentos",
}

LAYOUTS: dict[str, dict] = {}


LAYOUTS["shuffle"] = {
    "lede": "El bono que publica Shuffle es un rakeback de casino: 5 % de la ventaja de la casa, en efectivo, desde Bronze. Antes del primer retiro piden documento.",
    "rev": "Bono, países, retiros, pagos y licencia leídos el 24 de diciembre de 2026. Solo para mayores de 18.",
    "facts": [
        ("Bono", "5 % de rakeback. También publica un bono de 100 % hasta 1.000 USD", False),
        ("Antes de retirar", "Apostar 1 vez el depósito", False),
        ("Documentos", "Antes del primer retiro", False),
        ("Países", "No nombra países de Latinoamérica", False),
    ],
    "band_title": "Antes de depositar en Shuffle",
    "band": [
        ("Piden documento para retirar", "Los términos piden pasaporte, DNI o licencia antes del primer retiro."),
        ("Hay que apostar el depósito", "Los términos §10.2 piden apostar el 100 % del depósito antes de retirar. Hacen una excepción si retiras cripto a la misma dirección y red del depósito. La ayuda no menciona esa excepción."),
        ("La lista no nombra países de Latinoamérica", "Los términos §8.3 prohíben, entre otros, Curazao, las Islas Caimán, España y Estados Unidos. También excluyen cualquier lugar donde Shuffle necesitaría una licencia. Que tu país no figure no confirma que sea legal."),
    ],
    "bonus_title": "El rakeback de Shuffle",
    "flow": [
        ("Apuestas, en un juego con 2 % de ventaja", "1.000 USDT"),
        ("La casa espera ganar", "20 USDT"),
        ("Shuffle te devuelve", "1 USDT"),
    ],
    "bonus_note": "El 5 % es de la ventaja de la casa, no del depósito. Es efectivo, en casino, no en deportes. No es un bono que iguala tu depósito.",
    "bonus_after": [
        (
            "También hay un bono de primer depósito",
            "Una página de registro de Shuffle ofrece 100 % con un depósito de 20 a 1.000 USD. Tienes que apostar 35 veces el depósito más el bono. Si depositas 100 USD, son 7.000 USD en apuestas. Según las bases generales, tienes 30 días y la apuesta máxima es de 10 USD. Pídelo antes de apostar.",
        ),
        (
            "",
            "Otra página ofrece 200 %, con un depósito de 100 a 1.000 USD y 40 veces el depósito más el bono. No sabemos cuál verá tu cuenta. Las bases dicen que un bono puede limitarse por país.",
        ),
    ],
    "dl": [
        ("Cuándo empieza", "Al apostar 1.000 USD en total, rango Bronze."),
        ("Dónde se reclama", "En la página VIP."),
        ("Qué no cuenta", "Las apuestas de deportes. Tampoco es un bono que iguala tu depósito."),
    ],
    "pays_title": "Depositar y retirar en tu moneda",
    "pays": [
        {
            "title": "Argentina",
            "rows": [
                ("Depositas con", "Transferencia inmediata, Mercado Pago o NaranjaX, al CBU, CVU o alias que te muestran."),
                ("Retiras a", "Un CBU o CVU de 22 dígitos a tu nombre, con el mismo CUIT o CUIL."),
                ("Por operación", "Mínimo 7.500 ARS y máximo 7.500.000 ARS."),
                ("Comisión de Shuffle", "Shuffle no cobra comisión."),
                ("Te piden", "Documento con foto, antes de cobrar."),
            ],
            "source": "Ayuda actualizada el 18 de noviembre de 2026, leída el 24 de diciembre de 2026.",
        },
        {
            "title": "México",
            "rows": [
                ("Depositas con", "SPEI."),
                ("Retiras a", "Una CLABE, por transferencia."),
                ("Por operación", "Mínimo 90 MXN y máximo 20 mil MXN."),
                ("Comisión de Shuffle", "Sin comisión de Shuffle."),
                ("Te piden", "Verificación de nivel 2 y la CLABE a nombre del titular."),
            ],
            "source": "Ayuda actualizada el 21 de octubre de 2026, leída el 24 de diciembre de 2026.",
        },
    ],
    "pays_none": "Chile, Colombia y Perú: no encontramos un artículo de moneda local en la ayuda de Shuffle, búsqueda del 15 de octubre de 2026. Brasil tiene PIX. Pagar en moneda local no es una licencia local.",
    "pays_warn": False,
    "steps_title": "Qué te piden para verificar la cuenta",
    "steps": [
        ("1", "Email"),
        ("2", "Datos básicos"),
        ("3", "Documento de gobierno"),
        ("4", "Prueba de domicilio"),
    ],
    "steps_note": "Los términos piden el documento antes del primer retiro. Ayuda de verificación y términos, leídos el 25 de septiembre de 2026.",
    "promo": None,
    "faqs": [
        (
            "¿El rakeback de Shuffle es un bono de bienvenida con rollover?",
            "No. El rakeback es el 5 % de la ventaja de la casa, en efectivo, en juegos de casino y no en deportes. Aparte, Shuffle publica un bono de primer depósito de 100 % hasta 1.000 USD, con 35 veces el depósito más el bono. Leído el 24 de diciembre de 2026.",
        ),
        (
            "¿Cuándo piden documento?",
            "Los términos dicen que pueden exigir pasaporte, DNI o licencia al cruzar un umbral y, en cualquier caso, antes del primer retiro. La ayuda describe niveles: email, datos básicos, documento de gobierno y prueba de domicilio. Lectura del 25 de septiembre de 2026.",
        ),
        (
            "¿Qué licencia publica Shuffle?",
            "El número es OGL/2024/1337/0628, Natural Nine B.V. /info/license dice Curaçao Gaming Control Board; los términos y el certificado CGA dicen Curaçao Gaming Authority. Una licencia offshore no es una licencia local de tu país. +18.",
        ),
        (
            "¿Puedo depositar en pesos?",
            "Sí, en Argentina y en México, según la ayuda de Shuffle. En Argentina el retiro es a un CBU o CVU a tu nombre. En México el depósito es por SPEI y el retiro a una CLABE. Pagar en moneda local no es una licencia local.",
        ),
        (
            "¿Shuffle puede pedirme demostrar de dónde sale mi dinero?",
            "Sí. Los términos §5.4 le permiten pedir extractos bancarios, recibos de sueldo o declaraciones de impuestos, y limitar depósitos, apuestas y retiros mientras los revisa. También tienes que depositar con un medio de pago a tu nombre (§9.3). Términos de Shuffle, leídos el 31 de diciembre de 2026.",
        ),
    ],
    "more": [
        "Empresa: Natural Nine B.V. (160998), Korporaalweg 10, Willemstad. Declarado en /info/license, términos y página de inicio.",
        "Licencia: la lista del regulador del 23 dic 2026 la muestra como 'Indefinite', sin fecha de vencimiento.",
        "Level Up, abierta hasta el 8 de enero de 2027, 00:00 UTC. Es el 7 de enero a las 18:00 de México, 19:00 de Colombia y Perú, y 21:00 de Argentina.",
        "Hay sportsbook. El rakeback no corre en deportes. Lectura del 3 de octubre de 2026.",
        "La página de inicio declara depósitos fiat con tarjeta, Apple Pay y Google Pay, vía socios de pago, más cripto. USDT aparece solo en el ejemplo de rakeback, no como catálogo de redes. Catálogo: dato sin confirmar, 3 de octubre de 2026.",
        "Idiomas del operador: dato sin confirmar, 3 de octubre de 2026.",
        'Guías: <a href="/guias/cashback-rakeback-lossback/">cashback, rakeback y lossback</a>, <a href="/retiros/">retiros</a>, <a href="/guias/como-leer-una-promo-casino/">cómo leer una promo</a>.',
        WARN_TEXT,
    ],
    "sources": [
        ("https://shuffle.com/", "shuffle.com", "página de inicio"),
        ("https://shuffle.com/info/license", "Licencia", "leída con los términos"),
        ("https://shuffle.com/info/terms", "Términos", "documento antes del primer retiro"),
        ("https://help.shuffle.com/en/articles/6918878-account-verification", "Verificación de cuenta", "niveles de documentos"),
        ("https://help.shuffle.com/en/articles/6941286-coin-mixing", "Coin-mixing", "apostar 1 vez el depósito"),
        ("https://help.shuffle.com/en/articles/10020509-how-does-rakeback-work", "Rakeback", "leído el 28 de septiembre de 2026"),
        ("https://help.shuffle.com/en/articles/10020510-how-do-i-earn-rakeback", "Cómo se gana el rakeback", "Bronze y página VIP"),
        ("https://help.shuffle.com/en/articles/8528228-shuffle-level-up-bonus", "Level Up", "abierta hasta el 8 de enero de 2027, 00:00 UTC"),
        ("https://shuffle.com/promotions/level-up", "Promo Level Up", "abierta hasta el 8 de enero de 2027, 00:00 UTC"),
        ("https://help.shuffle.com/en/articles/17684669-how-to-deposit-and-withdraw-with-spei", "SPEI / MXN", "leído el 24 de diciembre de 2026"),
        ("https://shuffle.com/landing/1000-deposit-bonus", "Bono de 100 %", "leído el 24 de diciembre de 2026"),
        ("https://shuffle.com/landing/2000-deposit-bonus-1", "Bono de 200 %", "leído el 24 de diciembre de 2026"),
        ("https://shuffle.com/info/deposit-bonus-tcs", "Bases de los bonos", "leídas el 24 de diciembre de 2026"),
        ("https://cga.cw/register/verify/OGL/2024/1337/0628", "Registro CGA", "consultado el 24 de diciembre de 2026"),
        (CGA_PDF, "Lista de licencias CGA", "23 de diciembre de 2026"),
        (WARN_URL, "Aviso de Brasil", "25 de noviembre de 2026"),
        (BNLDATA, "BNLData, MP 1.394/2026", "24 de diciembre de 2026"),
    ],
}

LAYOUTS["stake"] = {
    "first": "No acepta Argentina, Brasil, Colombia, Cuba, México, Paraguay ni Perú.",
    "lede": "El bono de bienvenida publicado es rakeback de 3,5 % de la ventaja de la casa, con código. Los términos listan esos siete países, entre otros, como jurisdicciones prohibidas.",
    "rev": "Términos, ayuda del bono de bienvenida y registro de licencias leídos el 24 de diciembre de 2026. Certificado, el 31 de octubre de 2026. Solo para mayores de 18.",
    "facts": [
        ("Bono", "3,5 % de rakeback, con código", False),
        ("Antes de retirar", "Apostar 1 vez el depósito", False),
        ("Documentos", "Pasaporte, DNI o licencia. Puede pedirlos en cualquier momento", False),
        ("Países", "No acepta Argentina, Brasil, Colombia, Cuba, México, Paraguay ni Perú", True),
    ],
    "band_title": "Antes de depositar en Stake",
    "band": [
        ("Siete países de la región no pueden usarlo", "Los términos §14.3 listan Argentina, Brasil, Colombia, Cuba, México, Paraguay y Perú como jurisdicciones prohibidas."),
        ("Chile bloqueó stake.com", "El 1 de septiembre de 2026 Subtel ordenó bloquear stake.com junto con otros 41 sitios. " + CHILE_LEY),
        ("Puede pedirte documentos en cualquier momento", "Los términos §4.8 y §8.12 le permiten pedirlos cuando quiera y antes de cualquier retiro. No publican un monto."),
    ],
    "bonus_title": "El rakeback de Stake",
    "flow": [
        ("Apuestas, en un juego con 2 % de ventaja", "1 BTC"),
        ("La casa espera ganar", "0,02 BTC"),
        ("Stake te devuelve", "0,0007 BTC"),
    ],
    "bonus_note": "El bono de bienvenida desbloquea rakeback Bronze, 3,5 % de la ventaja de la casa, con un código. No es un bono que iguala tu depósito. La ayuda da un ejemplo de 30 veces para un bono de depósito y no fija ese producto como bono de bienvenida.",
    "dl": [
        ("Cuándo empieza", "Tienes 24 horas desde que abres la cuenta para ingresar el código. Después ya no se puede. Ayuda del 24 de noviembre de 2026."),
        ("Qué no cuenta", "No es un bono que iguala tu depósito con rollover fijo."),
    ],
    "pays_title": "Depositar y retirar en tu moneda",
    "pays": [],
    "pays_none": "Argentina, Brasil, Colombia, Cuba, México, Paraguay y Perú están prohibidos en Stake.com. En Chile, stake.com está bloqueado por orden de Subtel. " + CHILE_LEY + " La ayuda de tarjetas lista moneda local en Costa Rica, Guatemala, Honduras, Jamaica, Nicaragua y Trinidad y Tobago, y dólares en Ecuador, El Salvador, Haití, Panamá, República Dominicana y Uruguay. En Bolivia, una guía de Stake del 13 de mayo de 2026 describe depósitos y retiros de 40 a 6.000 bolivianos por operación, con documento de identidad. Lectura del 24 de diciembre de 2026. Pagar en moneda local no es una licencia local.",
    "pays_extra": "Ojo con Paraguay: la ayuda de tarjetas todavía lo lista con dólares, pero los términos lo prohíben.",
    "pays_warn": False,
    "steps_title": "Qué te piden para verificar la cuenta",
    "steps": None,
    "steps_list": [
        "Pasaporte, o",
        "DNI de ambos lados, o",
        "Licencia de ambos lados.",
        "Foto y vigencia de al menos 3 meses. Stake puede pedirlos en cualquier momento, y puede frenar un retiro hasta comprobar tu identidad (términos §4.8, §8.1 y §8.12, leídos el 24 de diciembre de 2026).",
    ],
    "steps_note": "",
    "promo": None,
    "faqs": [
        (
            "¿El bono de bienvenida de Stake es un bono que iguala tu depósito?",
            "No, en lo publicado en la ayuda del 24 de agosto de 2026. El bono de bienvenida desbloquea rakeback Bronze: 3,5 % de la ventaja de la casa, con un código. El rollover de un bono de depósito varía; la ayuda da un ejemplo de 30 veces y no fija un bono que iguala tu depósito.",
        ),
        (
            "¿De dónde sale la licencia si el pie del sitio no la muestra?",
            "De los términos de Stake.com (§1.1) y del registro del regulador de Curazao: Medium Rare N.V., OGL/2024/1451/0918. El sello del pie del sitio enlaza a ese registro, donde la licencia figura en evaluación (consultado el 24 de diciembre de 2026).",
        ),
        (
            "¿Cuándo piden el documento?",
            "En cualquier momento, según los términos §4.8, y también antes de cualquier retiro, según §8.12. No publican un monto. Aceptan pasaporte, documento nacional de ambos lados o licencia de ambos lados, con vigencia de al menos 3 meses. Leído el 24 de diciembre de 2026.",
        ),
        (
            "¿Stake.com acepta Argentina, Colombia, México o Perú?",
            "No. Los términos §14.3, leídos el 24 de diciembre de 2026, prohíben esos cuatro países y también Brasil, Cuba y Paraguay, entre otros. Stake.com no es el sitio de PBA, ni stake.mx, ni stake.com.co, ni stake.pe.",
        ),
        (
            "¿Cómo cierro mi cuenta de Stake?",
            'En la configuración, entra a "Responsible Gambling" y elige "Account Closure". El cierre es inmediato, pero puedes reabrirla después de 24 horas. Stake no borra los datos por completo. La ayuda no dice qué pasa con el saldo, así que retíralo antes. Si quieres dejar de jugar, pide la autoexclusión, que dura al menos seis meses. Ayuda del 9 y del 24 de noviembre de 2026.',
        ),
        (
            "Perdí el acceso a mi 2FA de Stake. ¿Qué hago?",
            "Escribe a recovery@stake.com desde el correo de tu cuenta. Stake te pedirá datos para comprobar que es tuya y dice que devuelve el acceso dentro de las 48 horas después de verificarlos. No abras otra cuenta: solo se permite una. Ayuda del 24 de noviembre de 2026.",
        ),
        (
            "¿Por qué Stake no me deja retirar?",
            "Las causas más comunes que publican sus términos y su ayuda son no haber apostado el 100 % del depósito antes de retirar (§8.5 y §8.10), tener una verificación de identidad pendiente (§4.8 y §8.12) o intentar operar desde una jurisdicción prohibida (§14.3, que incluye Argentina, Colombia, México y Perú en Stake.com). Si usas un sitio local como stake.com.co o stake.pe, rigen sus propias reglas y métodos.",
        ),
        (
            "¿Stake cobra comisión por retirar?",
            "Puede cobrar una comisión por retiro cripto aparte del mínimo. En su ayuda para retirar USDT (revisada el 16 de diciembre de 2026) imprime 1.00000000 USDT como comisión descontada del saldo, y aclara que la cifra vigente es la que aparece en la parte inferior de la pantalla de retiro antes de confirmar.",
        ),
    ],
    "more": [
        "Licencia: la lista del regulador del 23 dic 2026 muestra 'Assessment in progress' y, como fecha de vencimiento, el 9 jun 2026.",
        "Sportsbook declarado en la ayuda. No pudimos leer stake.com/sports el 3 de octubre de 2026.",
        "Antes de retirar hay que apostar el 100 % del depósito, en cripto y en moneda local, ayuda del 24 de agosto de 2026. En cripto no hay plazo en horas. En moneda local, la ayuda habla de hasta 3 días hábiles.",
        'Stake.com no es el sitio de PBA ni los sitios locales. Guía: <a href="/guias/stake-por-pais/">Stake por país</a>.',
        'Guías: <a href="/retiros/">retiros</a>, <a href="/guias/cashback-rakeback-lossback/">cashback, rakeback y lossback</a>.',
        WARN_TEXT,
    ],
    "sources": [
        ("https://stake.com/", "stake.com", "página de inicio"),
        ("https://help.stake.com/en/articles/5091363-how-to-get-my-welcome-offer", "Welcome offer", "ayuda del 24 de noviembre de 2026"),
        ("https://help.stake.com/en/articles/5886574-proof-of-identity-acceptable-documentation", "Proof of identity", "24 de noviembre de 2026"),
        ("https://stake.com/policies/terms", "Términos", "leídos el 24 de diciembre de 2026"),
        ("https://cga.cw/register/verify/OGL/2024/1451/0918", "Registro CGA", "consultado el 24 de diciembre de 2026"),
        (CGA_PDF, "Lista de licencias CGA", "23 de diciembre de 2026"),
        ("https://help.stake.com/en/articles/8222435-local-currency-can-i-use-my-credit-card-for-deposit", "Ayuda de tarjetas", "24 de noviembre de 2026"),
        ("https://stake.com/blog/how-to-deposit-bolivian-boliviano-bob", "Guía de Bolivia", "13 de mayo de 2026"),
        ("https://help.stake.com/en/articles/5091165-crypto-how-to-make-a-withdrawal", "Retiro cripto", "ayuda"),
        ("https://help.stake.com/en/articles/4915741-crypto-help-with-withdrawals", "Ayuda de retiros cripto", "ayuda"),
        ("https://help.stake.com/en/articles/4929043-what-is-a-wager-requirement-for-crypto", "Apuesta en cripto", "100 % del depósito"),
        ("https://help.stake.com/en/articles/8226254-is-there-a-wager-requirement-for-local-currencies", "Apuesta en moneda local", "100 % del depósito"),
        ("https://help.stake.com/en/articles/9609744-what-is-a-deposit-bonus-requirement", "Bono de depósito", "ejemplo de 30 veces"),
        ("https://www.subtel.gob.cl/subtel-ordena-bloqueo-de-42-sitios-de-apuestas-online/", "Subtel: bloqueo de 42 sitios", "1 de septiembre de 2026"),
        (
            "https://cert.cga.cw/certificate?id=ZXlKcGRpSTZJbkJtT0dKb04zWTRhbmc1VERsd1RXTTRRMjVHZDNjOVBTSXNJblpoYkhWbElqb2lSVEJwU2t0emJYSm9LMUkzYm04NVVqSkZRMnRxZHowOUlpd2liV0ZqSWpvaVpEWm1NV0kwT1dNeE9XVmpaVFkyTnpFd01HVmpPV1V4WmpWaU5qRm1NVEprWXpjd05tTTJaamczWkdNM1pHSXdaVEl6T1RFeVlUSXlOell6TnpJNVpTSXNJblJoWnlJNklpSjk%3D",
            "Certificado CGA",
            "leído el 31 de octubre de 2026",
        ),
        (WARN_URL, "Aviso de Brasil", "25 de noviembre de 2026"),
        (BNLDATA, "BNLData, MP 1.394/2026", "24 de diciembre de 2026"),
        ("https://help.stake.com/en/articles/10763642-closing-your-account", "Cierre de cuenta", "ayuda del 9 de noviembre de 2026"),
        ("https://help.stake.com/en/articles/8572588-can-i-delete-my-account", "Borrar la cuenta", "ayuda del 24 de noviembre de 2026"),
        ("https://help.stake.com/en/articles/4793477-self-exclusion-and-account-closure", "Autoexclusión y cierre", "ayuda de Stake"),
        ("https://help.stake.com/en/articles/5222684-what-to-do-if-you-are-unable-to-access-your-two-factor-authentication-2fa", "Recuperar el 2FA", "ayuda del 24 de noviembre de 2026"),
        ("https://help.stake.com/en/articles/6331614-crypto-how-to-withdraw-usdt", "Cómo retirar USDT", "ayuda leída el 16 de diciembre de 2026"),
    ],
}

LAYOUTS["rainbet"] = {
    "lede": "Rainbet publica dos caminos de bienvenida: uno con 40 veces el depósito más el bono y otro sin ese requisito. Sus páginas no coinciden en la apuesta máxima, 2 % o 1 %. Revisar la ley local es responsabilidad tuya. +18.",
    "rev": "Bono, retiros y documentos leídos el 23 de diciembre de 2026. Solo para mayores de 18.",
    "facts": [
        ("Bono", "Apuestas 40 veces el depósito más el bono, o eliges el camino sin ese requisito", False),
        ("Antes de retirar", "Apostar 1 vez el depósito", False),
        ("Documentos", "Pueden pedirlos en cualquier momento", False),
        ("Países", "No nombra países de Latinoamérica", False),
    ],
    "band_title": "Antes de depositar en Rainbet",
    "band": [
        ("Dos caminos, y la ayuda muestra uno", "La página de inicio y los términos de promociones muestran dos caminos. La ayuda First Deposit Promotion dice que hay uno solo, el de 40 veces."),
        ("Apuesta máxima: 2 % o 1 %", "Los términos y la página de inicio dicen 2 % del depósito. La ayuda Deposit Bonus Terms and Conditions dice 1 %."),
        ("Pueden pedir documentos cuando quieran", "Los términos permiten pedir documento, domicilio o selfie antes de un retiro o en cualquier momento."),
    ],
    "bonus_title": "El bono de bienvenida de Rainbet",
    "flow": [
        ("Depositas, mínimo 30 USD y máximo 700 USD por tramo", "100 USD"),
        ("Camino de 40 veces: apuestas 40 veces el depósito más el bono", "40 veces"),
        ("Camino sin ese requisito: hasta 100 % que se reclama al jugar; lo desbloqueado se puede retirar", "100 %"),
    ],
    "bonus_note": "Camino de 40 veces: 100 % más 20 giros, luego 50 % más 20, luego 100 % más 20. Giros en Sweet Bonanza. RTP mayor a 97,4 %, Hacksaw y Nolimit quedan fuera.",
    "bonus_warn": "Apuesta máxima con el bono activo: 2 % del depósito según la página de inicio y los términos de promociones; 1 % del depósito por apuesta según la ayuda Deposit Bonus Terms and Conditions. Sus páginas no coinciden. Revisa lo que muestra tu cuenta.",
    "dl": [
        ("Cuándo empieza", "Hay que optar en la página de promociones."),
        ("Dónde se reclama", "En promociones, antes de depositar."),
        ("Qué no cuenta", "Slots con RTP mayor a 97,4 %. Los giros solo valen desde un país que admita Pragmatic Play."),
    ],
    "pays_title": "Depositar y retirar en tu moneda",
    "pays": [
        (
            "Retiro fiat con AstroPay",
            "AstroPay: Argentina, Chile, Colombia, Ecuador, México y Uruguay. " + CHILE_LEY + " Perú no figura. Mínimo 50, sin moneda aclarada. Comisión 0,5 %. Cuenta AstroPay activa. Leído el 23 de diciembre de 2026.",
        ),
        (
            "Retiro en cripto",
            "Mínimo 15 USD. Suele procesarse en 5 a 15 minutos, sin plazo garantizado. Solo cobra la comisión de la red. Leído el 23 de diciembre de 2026.",
        ),
    ],
        "pays_none": "Perú no figura en AstroPay. Antes de retirar, apostar 1 vez el depósito.",
    "pays_warn": False,
    "steps_title": "Qué te piden para verificar la cuenta",
    "steps": None,
    "steps_list": [
        "En cripto, la ayuda dice que no pide documentos para jugar o retirar. Interac pide nivel 2.",
        "Los términos permiten pedir documento, domicilio o selfie en cualquier momento.",
        "Si no se completa en 72 horas, pueden restringir la cuenta. Puede tardar hasta 7 días hábiles.",
        "Las dos páginas siguen publicadas. Leídas el 23 de diciembre de 2026.",
    ],
    "steps_note": "",
    "promo": {
        "k": "Promo abierta",
        "title": "Christmas Cash Bonanza",
        "body": "Torneo de 100.000 USD para 100 ganadores. Termina el 31 de diciembre. 22:59 de México, 23:59 de Colombia y Perú. En Argentina, 01:59 del 1 de enero. Inscríbete dentro del juego. Premios en efectivo.",
        "href": "/actualidad/#lobby-rainbet-christmas-cash-bonanza-2026-12-19",
    },
    "faqs": [
        (
            "¿Rainbet tiene un solo camino de bienvenida o dos?",
            "La página de inicio y los términos de promociones, leídos el 23 de diciembre de 2026, muestran dos caminos: 40 veces sobre depósito más bono, y otro sin ese rollover. La ayuda First Deposit Promotion, leída el mismo día, dice que hay uno solo, el de 40 veces. No resolvemos cuál aplica a tu cuenta.",
        ),
        (
            "¿La apuesta máxima con el bono es 2 % o 1 %?",
            "Los términos de promociones y la página de inicio, leídos el 23 de diciembre de 2026, dicen 2 % del depósito. La ayuda Deposit Bonus Terms and Conditions, leída el mismo día, dice 1 %. Sus páginas no coinciden. Revisa lo que muestra tu cuenta antes de depositar.",
        ),
        (
            "¿Cuál es el mínimo de retiro en Rainbet?",
            "Según los términos, §8.1, leídos el 23 de diciembre de 2026, el mínimo es 15 USD o el equivalente. Con AstroPay, la ayuda de retiro fiat, leída el mismo día, dice mínimo 50, sin aclarar la moneda, y una comisión de 0,5 %.",
        ),
        (
            "¿Rainbet pide documentos para retirar?",
            "La ayuda, leída el 23 de diciembre de 2026, dice que en cripto no pide verificación para jugar o retirar. Los términos, §8.3 y §20.1, leídos el mismo día, permiten pedir documento, domicilio o selfie antes de un retiro o en cualquier momento. Las dos páginas siguen publicadas.",
        ),
    ],
    "more": [
        "Licencia: el registro muestra como fecha de vencimiento el 13 jun 2027.",
        "Los términos §4.1.3, leídos el 23 de diciembre de 2026, restringen Estados Unidos, Francia, Países Bajos, Australia, Austria, Alemania, Reino Unido y España, con sus territorios donde aplica. Ningún país de Latinoamérica está nombrado.",
        "Sportsbook declarado en la página de inicio y en /sportsbook. Lectura del 3 de octubre de 2026.",
        "FAQ del 25 de septiembre de 2026: BTC, ETH, LTC, XRP, SOL, TRX, BNB, USDT, USDC. Redes: dato sin confirmar, 3 de octubre de 2026.",
        "Sin comisión de retiro si el depósito se apostó al menos una vez; el doble si tomaste una promoción, términos §8.2. El retiro en cripto no cobra comisión de transacción, solo la de la red.",
        'Guías: <a href="/paises/colombia/">Rainbet en Colombia</a>, <a href="/guias/rainbet-que-se-puede-verificar/">licencia y dueño de Rainbet</a>, <a href="/retiros/">retiros</a>.',
        LAW,
        WARN_TEXT,
    ],
    "sources": [
        ("https://rainbet.com/", "Página de inicio de Rainbet", "leída el 23 de diciembre de 2026"),
        ("https://rainbet.com/deposit-promotion-terms", "Términos de promociones", "leídos el 23 de diciembre de 2026"),
        ("https://help.rainbet.com/en/articles/15268657-first-deposit-promotion", "Ayuda: First Deposit Promotion", "leída el 23 de diciembre de 2026"),
        ("https://help.rainbet.com/en/articles/9831951-deposit-bonus-terms-and-conditions", "Ayuda: Deposit Bonus Terms and Conditions", "leída el 23 de diciembre de 2026"),
        ("https://rainbet.com/terms", "Términos de servicio", "leídos el 23 de diciembre de 2026"),
        ("https://help.rainbet.com/en/articles/15254950-how-to-make-a-fiat-withdraw", "Ayuda: retiro fiat", "leída el 23 de diciembre de 2026"),
        ("https://help.rainbet.com/en/articles/15254412-how-to-make-a-crypto-withdraw", "Ayuda: retiro cripto", "leída el 23 de diciembre de 2026"),
        ("https://help.rainbet.com/en/articles/15264824-kyc", "Ayuda: documentos", "leída el 23 de diciembre de 2026"),
        ("https://help.rainbet.com/en/articles/16312455-wager-requirement-for-deposits", "Ayuda: requisito de apuesta del depósito", "leída el 23 de diciembre de 2026"),
        (ANJOUAN, "Registro de Anjouan", "consultado el 24 de diciembre de 2026"),
        (WARN_URL, "Aviso de Brasil", "25 de noviembre de 2026"),
        (BNLDATA, "BNLData, MP 1.394/2026", "24 de diciembre de 2026"),
    ],
}

LAYOUTS["cloudbet"] = {
    "lede": "El paquete de bienvenida de Cloudbet llega hasta 2.500 USD en 30 días, con 10 % de rakeback en casino y cash drops, y no incluye giros gratis. Revisar la ley local es responsabilidad tuya. +18.",
    "rev": "Bono, giros, documentos, pagos y países leídos el 23 de diciembre de 2026. Solo para mayores de 18.",
    "facts": [
        ("Bono", "Hasta 2.500 USD en 30 días", False),
        ("Antes de retirar", "Apostar el depósito. Sus páginas no coinciden en cuánto", False),
        ("Documentos", "Al llegar a 2.200 USD depositados", False),
        ("Países", "Excluye Cuba. Su ayuda dice que acepta Sudamérica", False),
    ],
    "band_title": "Antes de depositar en Cloudbet",
    "band": [
        ("El calendario se pierde en 24 horas", "Lo del Rewards Calendar se desbloquea a las 00:00 UTC y hay que reclamarlo en 24 horas."),
        ("Documentos al llegar a 2.200 USD", "Los términos piden verificar cuando los depósitos acumulados llegan a 2.200 USD o los superan."),
        ("Sus páginas no coinciden en el retiro", "Los términos piden apostar al menos el total de los depósitos. La ayuda pide 100 % sin verificar y 25 % verificado."),
    ],
    "after_band": [
        (
            "¿Cloudbet da giros gratis?",
            "No como parte del paquete de bienvenida. Los giros solo los recibe quien fue avisado por Cloudbet o usó un código válido. Duran 7 días. El 23 de diciembre de 2026 su página de promociones no mostraba una oferta pública de giros gratis.",
        ),
        (
            "¿Cloudbet tiene bono sin depósito?",
            "El 23 de diciembre de 2026 no encontramos un bono sin depósito entre las promociones publicadas. La ayuda dice que no tiene un bono de depósito tradicional, sino el paquete de bienvenida.",
        ),
    ],
    "bonus_title": "El paquete de bienvenida de Cloudbet",
    "flow": [
        ("Tope en 30 días desde la primera apuesta", "2.500 USD"),
        ("Casino: rakeback de la ventaja de la casa, más cash drops diarios", "10 %"),
        ("Plazo para reclamar lo que va al calendario", "24 horas"),
    ],
    "bonus_note": "Se activa con el primer depósito, sin código. Deportes: un cash drop por semana, sin rakeback. Acaba a los 30 días o a 2.500 USD. Sin requisito de apuesta publicado para el paquete.",
    "dl": [
        ("Cuándo empieza", "Los 30 días empiezan con la primera apuesta después del primer depósito."),
        ("Dónde se reclama", "El rakeback directo entra al saldo. Lo del calendario se reclama en Rewards."),
        ("Qué no cuenta", "Las apuestas de deportes no suman rakeback. El paquete no incluye giros gratis."),
    ],
    "pays_title": "Depositar y retirar en tu moneda",
    "pays": [
        (
            "México, Colombia y Chile",
            "Depósitos en cripto. Sin cripto, Swapped: SPEI en México, PSE en Colombia, Khipu o Webpay en Chile. " + CHILE_LEY + " Leído el 23 de diciembre de 2026.",
        ),
        (
            "Retiro en cripto",
            "Desde Withdraw. Muestra la comisión de red. Suele ser al instante. Sin nivel 2, tope de 2.200 USD por día. Leído el 23 de diciembre de 2026.",
        ),
    ],
    "pays_none": "Argentina y Perú no figuran en la tabla de Swapped. Brasil figura con Pix. El depósito mínimo depende de la cripto: la ayuda en español dice primero mínimo 1 USD y más abajo que la mayoría está por debajo de 1 USD. Sus páginas no coinciden. Lectura del 23 de noviembre de 2026.",
    "pays_warn": False,
    "steps_title": "Qué te piden para verificar la cuenta",
    "steps": None,
    "steps_list": [
        "Nivel 2: documento con foto, prueba de domicilio y verificación de rostro.",
        "Los términos §21.1.5 piden verificar al llegar a 2.200 USD depositados, y pueden pedirla en cualquier momento.",
        "Sin nivel 2, tope de 2.200 USD en depósitos acumulados y 2.200 USD de retiro por día.",
        "Ayuda de niveles y términos, leídos el 23 de diciembre de 2026.",
    ],
    "steps_note": "",
    "promo": None,
    "faqs": [
        (
            "¿Puedo depositar en Cloudbet en moneda local?",
            "Según su ayuda de métodos de pago, leída el 23 de diciembre de 2026, Cloudbet acepta depósitos en cripto. Si no tienes cripto, la compra pasa por Swapped. SPEI en México, PSE en Colombia, Khipu o Webpay en Chile. " + CHILE_LEY + " Argentina y Perú no figuran. +18.",
        ),
        (
            "¿Qué licencia publica Cloudbet?",
            "Curazao, OGL/2024/328/0599, a nombre de Halcyon Super Holdings B.V. (148526). En el registro del regulador figura en evaluación (consultado el 24 de diciembre de 2026). Una licencia offshore no es una licencia local de tu país. +18.",
        ),
        (
            "¿Cloudbet pide documentos para retirar?",
            "Sin nivel 2, la ayuda leída el 23 de diciembre de 2026 publica topes de 2.200 USD en depósitos acumulados y 2.200 USD de retiro por día. Los términos, §21.1.5, exigen verificar al llegar a 2.200 USD depositados.",
        ),
        (
            "¿Desde qué países restringe Cloudbet el registro?",
            "Los términos, §7.1.3, y la ayuda de jurisdicciones, leídos el 23 de diciembre de 2026, nombran a Cuba entre los países de habla hispana de Latinoamérica. Revisar la ley local es responsabilidad tuya. +18.",
        ),
        (
            "¿Cloudbet cobra si dejo de usar la cuenta?",
            "Puede hacerlo. Después de 12 meses sin entrar, apostar, depositar ni retirar, Cloudbet intenta contactarte. Si no respondes, puede cobrar 5 USD por mes hasta que vuelvas o el saldo llegue a cero. No te deja en negativo. Términos §7.1.11, leídos el 30 de diciembre de 2026.",
        ),
    ],
    "more": [
        "Licencia: la lista del regulador del 23 dic 2026 muestra 'Assessment in progress' y, como fecha de vencimiento, el 23 may 2026.",
        "Depósito mínimo: la ayuda en español, el 23 de noviembre de 2026, dice primero mínimo 1 USD y más abajo que la mayoría está por debajo de 1 USD. Sus páginas no coinciden.",
        "Apuesta mínima en deportes: la ayuda en español dice 0,10 USD; los términos dan otra cifra. En casino no hay un mínimo general publicado.",
        "Cloudbet tiene casino, slots y juegos propios como Plinko.",
        "Sportsbook declarado: /en/sports. Lectura del 3 de octubre de 2026.",
        "Giros: apuestas en slots cuentan 100 %, otros juegos de casino 10 %, y los juegos provably fair no cuentan. Piden verificar el teléfono. Perú, Nicaragua, Panamá y Cuba están excluidos de las ofertas de giros.",
        'Guías: <a href="/guias/cloudbet-registro-paises-kyc/">registro, países y documentos de Cloudbet</a>, <a href="/guias/plinko-cloudbet/">Plinko en Cloudbet</a>, <a href="/guias/pagar-para-retirar-bono-falso/">bonos falsos que piden pagar para retirar</a>.',
        LAW,
        WARN_TEXT,
    ],
    "sources": [
        ("https://www.cloudbet.com/en/help/terms", "Términos de Cloudbet", "leídos el 23 de diciembre de 2026"),
        ("https://www.cloudbet.com/en/support/articles/249240-how-does-the-welcome-package-work", "Welcome Package", "leído el 23 de diciembre de 2026"),
        ("https://www.cloudbet.com/en/support/articles/596040-do-you-offer-a-first-deposit-bonus", "Bono de depósito", "leído el 23 de diciembre de 2026"),
        ("https://www.cloudbet.com/en/support/articles/522553-how-to-collect-rewards-from-the-rewards-calendar", "Calendario", "leído el 23 de diciembre de 2026"),
        ("https://www.cloudbet.com/en/promotions/general/welcome-package", "Página del paquete", "leída el 23 de diciembre de 2026"),
        ("https://www.cloudbet.com/en/promotions", "Promociones", "leídas el 23 de diciembre de 2026"),
        ("https://www.cloudbet.com/en/promotions/casino/freespin-terms", "Free spins", "leídos el 23 de diciembre de 2026"),
        ("https://www.cloudbet.com/en/support/articles/101693-in-which-jurisdictions-is-cloudbet-not-available", "Jurisdicciones", "leídas el 23 de diciembre de 2026"),
        ("https://www.cloudbet.com/en/support/articles/703235-does-cloudbet-accept-casino-players-from-south-america", "Sudamérica", "leída el 23 de diciembre de 2026"),
        ("https://www.cloudbet.com/en/support/articles/415596-what-are-cloudbet-s-verification-levels", "Niveles", "leídos el 23 de diciembre de 2026"),
        ("https://www.cloudbet.com/en/support/articles/103199-what-is-my-maximum-daily-withdrawal-limit-on-cloudbet", "Tope diario", "leído el 23 de diciembre de 2026"),
        ("https://www.cloudbet.com/en/support/articles/420121-playthrough-requirement-when-withdrawing", "Playthrough", "leído el 23 de diciembre de 2026"),
        ("https://www.cloudbet.com/en/support/articles/103213-how-do-i-withdraw-funds-from-my-cloudbet-account", "Cómo retirar", "leído el 23 de diciembre de 2026"),
        ("https://www.cloudbet.com/en/support/articles/103366-which-payment-methods-does-cloudbet-accept", "Métodos de pago", "leídos el 23 de diciembre de 2026"),
        ("https://www.cloudbet.com/en/support/articles/107963-what-gambling-licenses-does-cloudbet-have", "Licencias", "leídas el 23 de diciembre de 2026"),
        ("https://cga.cw/register/verify/OGL/2024/328/0599", "Registro CGA", "consultado el 24 de diciembre de 2026"),
        (CGA_PDF, "Lista de licencias CGA", "23 de diciembre de 2026"),
        ("https://www.cloudbet.com/es/support/articles/103215-se-requiere-un-minimo-de-deposito", "Depósito mínimo", "ayuda en español, 23 de noviembre de 2026"),
        ("https://www.cloudbet.com/es/support/articles/103336-cual-es-la-apuesta-minima", "Apuesta mínima", "ayuda en español, 23 de noviembre de 2026"),
        (WARN_URL, "Aviso de Brasil", "25 de noviembre de 2026"),
        (BNLDATA, "BNLData, MP 1.394/2026", "24 de diciembre de 2026"),
    ],
}

LAYOUTS["roobet"] = {
    "lede": "Roobet publica rakeback al instante y, al registrarte, un 10 % extra durante 24 horas. Revisar la ley local es responsabilidad tuya. +18.",
    "rev": "Requisito de retiro, países, términos y licencia leídos el 24 de diciembre de 2026. Solo para mayores de 18.",
    "facts": [
        ("Bono", "Rakeback al instante y 10 % extra por 24 horas", False),
        ("Antes de retirar", "Apostar 1 vez el depósito", False),
        ("Documentos", "Pasaporte, licencia u otro documento. Puede pedirlos en cualquier momento", False),
        ("Países", "No acepta Cuba, Haití ni Nicaragua", False),
    ],
    "band_title": "Antes de depositar en Roobet",
    "band": [
        ("Primero apuestas el depósito", "La ayuda pide apostar el 100 % de cada depósito antes de retirar, en cripto y en moneda local. Las apuestas deportivas cuentan cuando se liquidan."),
        ("Puede pedirte documentos en cualquier momento", "Los términos §4.9 y §10.5 le permiten negar un retiro hasta verificar tu identidad. No publican un monto."),
        ("Cuba, Haití y Nicaragua están prohibidos", "Argentina, Chile, Colombia, México y Perú no figuran en la lista de países prohibidos (§3.5). Eso no confirma que sea legal donde vives, y varios proveedores bloquean juegos en la región."),
    ],
    "bonus_title": "El rakeback de Roobet",
    "flow": [
        ("Rakeback al instante: un porcentaje de lo apostado", "Al instante"),
        ("Se reclama cada 30 minutos, sin vencimiento", "30 minutos"),
        ("Al registrarte, durante 24 horas sobre ese rakeback", "+10 %"),
    ],
    "bonus_note": "No es un bono que iguala tu depósito. La ayuda no publica un número de veces de rollover. Ayuda de rewards, rechequeo del 3 de octubre de 2026.",
    "dl": [
        ("Cuándo empieza", "El rakeback corre al apostar. El 10 % extra dura 24 horas desde el registro."),
        ("Dónde se reclama", "Cada 30 minutos, según la ayuda de rewards."),
        ("Qué no cuenta", "No es un bono que iguala tu depósito."),
    ],
    "pays_title": "Depositar y retirar en tu moneda",
    "pays": [
        {
            "title": "Argentina",
            "rows": [
                ("Depositas con", "Bank Transfer desde Cash, con tu número de DNI. Transfieres el monto exacto. La acreditación puede tardar hasta 1 hora. Ese artículo no dice moneda ni límites."),
                ("Retiras a", "AstroPay: se pide desde Cash con el teléfono de tu cuenta AstroPay. Ese artículo no lista países."),
                ("Te piden", "Tu número de DNI para el depósito."),
            ],
            "source": "Ayuda de depósito del 18 de junio de 2025, leída el 15 de octubre de 2026. Ayuda de retiro con AstroPay del 24 de julio de 2026.",
        },
        (
            "Comisiones en moneda local",
            "Roobet cobra una comisión en los depósitos y en los retiros en moneda local, y puede cambiarla (términos §9.7 y §10.8). No publica el porcentaje. Tu banco o el proveedor puede cobrar aparte. Mira el monto en el cajero antes de confirmar. Lectura del 24 de diciembre de 2026.",
        ),
    ],
    "pays_none": "México, Chile, Colombia y Perú: no encontramos un artículo de moneda local, búsqueda del 15 de octubre de 2026. También hay compra de cripto vía Swapped. Pagar en moneda local no es una licencia local.",
    "pays_warn": False,
    "steps_title": "Qué te piden para verificar la cuenta",
    "steps": None,
    "steps_list": [
        "Nivel 2: pasaporte, licencia de conducir o documento de gobierno.",
        "Captura de frente y dorso.",
        "Roobet puede pedirlos en cualquier momento y limitar depósitos y retiros hasta que los entregues (términos §4.9, leídos el 24 de diciembre de 2026). No publica un monto.",
        "Ayuda de nivel 2, del 23 de julio de 2026.",
    ],
    "steps_note": "",
    "promo": None,
    "faqs": [
        (
            "¿El +10 % de Roobet es un bono que iguala tu depósito?",
            "No. La ayuda de rewards lo publica como un boost de bienvenida de +10 % durante 24 horas sobre el rakeback al instante. El rakeback al instante es un porcentaje de lo apostado, se reclama cada 30 minutos y no vence. Ese artículo no publica un número de veces de rollover.",
        ),
        (
            "¿Roobet tiene sportsbook?",
            "Su home, verificada el 31 de octubre de 2026, lista Sportsbook y Sports Betting. No abrimos el sportsbook con sesión iniciada ni revisamos sus mercados.",
        ),
        (
            "¿Qué licencia publica?",
            "Curazao, OGL/2024/687/0427, a nombre de Raw Entertainment B.V. En el registro del regulador figura como otorgada (consultado el 24 de diciembre de 2026). Una licencia offshore no es una licencia local de tu país. +18.",
        ),
        (
            "¿Puedo depositar en moneda local?",
            "En Argentina, la ayuda describe una transferencia bancaria con DNI. Para México, Chile, Colombia y Perú no encontramos un artículo de moneda local. Antes de retirar, tienes que apostar el 100 % del depósito.",
        ),
        (
            "¿Qué tengo que hacer antes de retirar?",
            "Apostar el 100 % de cada depósito, según la ayuda del 25 de febrero de 2026, leída el 24 de diciembre de 2026. Si recibes una propina de otro jugador, tienes que apostar el 30 % antes de retirarla.",
        ),
        (
            "¿Qué países no acepta Roobet?",
            "De Latinoamérica y el Caribe, los términos §3.5 nombran a Cuba, Haití, Nicaragua, Aruba, Bonaire, Curazao, Saba, San Eustaquio, Sint Maarten y San Martín. También prohíben otros países, como Estados Unidos y Reino Unido. Leído el 24 de diciembre de 2026.",
        ),
        (
            "¿Dónde reclamo si Roobet no resuelve mi caso?",
            "Primero escribe a soporte. Si el reclamo sigue sin resolverse, los términos §22.2 permiten llevarlo a Resolvo Curaçao. Es gratis para el jugador y su decisión es vinculante. Términos de Roobet, leídos el 30 de diciembre de 2026.",
        ),
    ],
    "more": [
        "Licencia: la lista del regulador del 23 dic 2026 la muestra como 'Indefinite', sin fecha de vencimiento.",
        "Cuba, Haití y Nicaragua figuran entre los territorios restringidos, términos §3.5 y ayuda del 25 de agosto de 2026.",
        "Varios proveedores de juegos bloquean países de la región: Argentina, a veces solo algunas provincias, Chile, Colombia, Ecuador, México, Perú y Uruguay. Ayuda del 1 de septiembre de 2026. Eso limita juegos, no necesariamente la cuenta.",
        "Heat Check terminó. El encabezado decía 4 de noviembre y los términos 3 de noviembre, sin zona horaria.",
        "El dominio roobet.com también figura en el registro de Anjouan con otra empresa, Ultima Spins Ltd, licencia ALSI-202507005-FI1, válida hasta el 16 de julio de 2027. Leído el 24 de diciembre de 2026.",
        'Guías: <a href="/retiros/">retiros</a>, <a href="/guias/cashback-rakeback-lossback/">cashback, rakeback y lossback</a>.',
        LAW,
        WARN_TEXT,
    ],
    "sources": [
        ("https://roobet.com/", "roobet.com", "home, 31 de octubre de 2026"),
        ("https://roobet.com/sports", "/sports", "sportsbook listado"),
        ("https://help.roobet.com/en/articles/9546773-rewards-explained", "Rewards", "rakeback y 10 % extra"),
        ("https://help.roobet.com/en/articles/14709132-level-2-verification", "Level 2", "documentos"),
        ("https://help.roobet.com/en/articles/4665363-depositing-to-roobet-using-cryptocurrency", "Depósito cripto", "ayuda"),
        ("https://help.roobet.com/en/articles/11979123-how-to-deposit-using-swapped", "Depósito con Swapped", "ayuda"),
        ("https://help.roobet.com/en/articles/4901197-welcome", "Welcome", "31 de octubre de 2026"),
        ("https://roobet.com/terms-and-conditions", "Términos", "leídos el 24 de diciembre de 2026"),
        ("https://help.roobet.com/en/articles/13239839-wagering-requirements", "Requisito de apuesta", "leído el 24 de diciembre de 2026"),
        ("https://help.roobet.com/en/articles/13686927-roobet-restricted-regions", "Países restringidos", "leídos el 24 de diciembre de 2026"),
        ("https://cga.cw/register/verify/OGL/2024/687/0427", "Registro CGA", "consultado el 24 de diciembre de 2026"),
        (CGA_PDF, "Lista de licencias CGA", "23 de diciembre de 2026"),
        (ANJOUAN, "Registro de Anjouan", "leído el 24 de diciembre de 2026"),
        ("https://roobet.com/promotions/nba-heat-check", "Heat Check", "promo terminada"),
        (WARN_URL, "Aviso de Brasil", "25 de noviembre de 2026"),
        (BNLDATA, "BNLData, MP 1.394/2026", "24 de diciembre de 2026"),
    ],
}

LAYOUTS["duelbits"] = {
    "lede": "Duelbits es un casino cripto con licencia de Curaçao. Sus páginas publican hasta 25 % de rakeback, pero no coinciden en cómo se reparte. Antes de retirar hay que apostar el 10 % del depósito.",
    "rev": "Rakeback, países, términos y licencia leídos el 24 de diciembre de 2026. Solo para mayores de 18.",
    "facts": [
        ("Bono", "Hasta 25 % de rakeback, de la ventaja de la casa", False),
        ("Antes de retirar", "Apostar el 10 % del depósito", False),
        ("Documentos", "Cerca de 2.000 EUR acumulados, o en cualquier momento", False),
        ("Países", "Acepta México, Argentina, Colombia, Chile y Perú. " + CHILE_LEY + " Excluye Cuba", False),
    ],
    "band_title": "Antes de depositar en Duelbits",
    "band": [
        ("El rakeback instantáneo es 5 % o 10 %", "Una página dice 5 % y otra dice 10 %. Las dos publican un máximo recurrente de 25 %."),
        ("Retiros solo en cripto", "No hay método en pesos mexicanos ni argentinos. MXN, ARS y CLP solo se muestran como moneda de referencia."),
        ("Pueden pedir documentos en cualquier momento", "El control reforzado llega cerca de 2.000 EUR acumulados, o cuando Duelbits lo pida."),
    ],
    "bonus_title": "El rakeback de Duelbits",
    "flow": [
        ("Instantáneo, según la página", "5 % o 10 %"),
        ("Diario, semanal y mensual, cada uno", "5 %"),
        ("Máximo recurrente", "25 %"),
    ],
    "bonus_note": "Es un porcentaje de la ventaja de la casa, no de lo que apuestas. Con 10 % instantáneo, la suma da 25 %. Con 5 %, da 20 %, aunque esa página también dice 25 %. Si no reclamas el diario, el semanal o el mensual, se reinicia. Lectura del 24 de diciembre de 2026.",
    "dl": [],
    "pays_title": "Depositar y retirar en tu moneda",
    "pays": [],
    "pays_none": "Duelbits no publica un método local de México ni de Argentina. El depósito fiat, cuando existe, es una compra de cripto con un tercero, por ejemplo PIX en Brasil o tarjetas. Los retiros son solo en cripto. Lista de cripto de esta revisión: BTC, ETH, LTC, SOL, XRP, DOGE, TRX, BNB, USDT, USDC, DAI, SHIB, APE y TRUMP.",
    "pays_warn": False,
    "steps_title": "Qué te piden para verificar la cuenta",
    "steps": None,
    "steps_list": [
        "Control reforzado cerca de 2.000 EUR acumulados en depósitos o retiros.",
        "Pueden pedirlo en cualquier momento.",
        "Ayuda, artículo 16335255, leída el 24 de octubre de 2026.",
    ],
    "steps_note": "",
    "promo": None,
    "faqs": [
        (
            "¿Qué licencia publica Duelbits?",
            "Curazao, OGL/2024/1507/0838, a nombre de Liquid Entertainment N.V. (153298). En el registro del regulador figura en evaluación (consultado el 24 de diciembre de 2026). Una licencia offshore no es una licencia local de tu país. +18.",
        ),
        (
            "¿Hay depósito en pesos de México o Argentina?",
            "No hay un método fiat de México ni de Argentina en la lista verificada el 24 de octubre de 2026. MXN, ARS y CLP solo se muestran como moneda de referencia. El depósito fiat, cuando existe, es una compra de cripto con un tercero. Los retiros son solo en cripto.",
        ),
        (
            "¿En qué países no se puede usar?",
            "Según el centro de ayuda (artículo 16451925), la lista de países restringidos incluye, entre otros, Cuba, Estados Unidos, Reino Unido, España, Francia e Italia. México, Argentina, Colombia, Chile, Perú y Brasil figuran como aceptados. " + CHILE_LEY + " Que acepte un país no es una licencia local. " + WARN_TEXT,
        ),
        (
            "¿Cuánto hay que apostar antes de retirar?",
            "Términos §5.3, leídos el 25 de noviembre de 2026: hay que apostar al menos el 10 % del depósito antes de retirar. Es una condición, no un plazo.",
        ),
        (
            "¿Puedo retirar mi saldo si me autoexcluyo de Duelbits?",
            "Pídelo a soporte durante las primeras 24 horas, antes de que empiece la autoexclusión. Los plazos son 1 semana, 1 mes, 6 meses o permanente, y no se pueden acortar. Cuando termina un plazo fijo, la cuenta no se reabre sola. Ayuda del 3 de agosto de 2026, leída el 16 de diciembre de 2026.",
        ),
    ],
    "more": [
        "Licencia: la lista del regulador del 23 dic 2026 muestra 'Assessment in progress' y, como fecha de vencimiento, el 24 dic 2025.",
        "Sportsbook declarado en la ayuda Fast Facts. Lectura del 24 de octubre de 2026.",
        "La ayuda dice que los retiros suelen procesarse al instante o en pocos minutos, sujetos a revisiones. Los plazos de los términos §7.3 son solo indicativos.",
        "El saldo se pierde tras 12 meses seguidos sin actividad. No ofrece límites de depósito. Sí ofrece autoexclusión por 1 semana, 1 mes, 6 meses o permanente.",
        "En febrero de 2024 y en septiembre de 2026 hubo incidentes en billeteras de Duelbits; según se informó, los fondos de los jugadores no se vieron afectados.",
        "El dominio duelbits.io figura en el registro de Anjouan con otra empresa, Elevated Entertainment Ltd, licencia ALSI-112310013-FI5, válida hasta el 12 de octubre de 2027. Leído el 24 de diciembre de 2026.",
        "Idiomas: el operador incluye español. El chat en español no está verificado, 24 de octubre de 2026.",
        WARN_TEXT,
    ],
    "sources": [
        ("https://duelbits.com/", "duelbits.com", "página de inicio"),
        ("https://duelbits.com/en/tos", "Términos", "§5.3 y §7.3, 25 de noviembre de 2026"),
        ("https://help.duelbits.io/", "help.duelbits.io", "ayuda, 24 de octubre de 2026"),
        ("https://cga.cw/register/verify/OGL/2024/1507/0838", "Registro CGA", "consultado el 24 de diciembre de 2026"),
        (CGA_PDF, "Lista de licencias CGA", "23 de diciembre de 2026"),
        (ANJOUAN, "Registro de Anjouan", "leído el 24 de diciembre de 2026"),
        (WARN_URL, "Aviso de Brasil", "25 de noviembre de 2026"),
        (BNLDATA, "BNLData, MP 1.394/2026", "24 de diciembre de 2026"),
        ("https://help.duelbits.com/en/articles/4789889-duelbits-self-exclusion-policy-a-comprehensive-guide", "Autoexclusión en Duelbits", "ayuda del 3 de agosto de 2026, leída el 16 de diciembre de 2026"),
    ],
}

LAYOUTS["goated"] = {
    "lede": "Goated pide nombre, nacimiento y dirección antes de depositar. El bono de primer depósito es 100 % hasta 1.000 USD. Revisar la ley local es responsabilidad tuya. +18.",
    "rev": "Términos, ayuda y registro leídos el 23 de diciembre de 2026. Solo para mayores de 18.",
    "facts": [
        ("Bono", "100 % hasta 1.000 USD. Apuestas 35 veces el depósito más el bono", False),
        ("Antes de retirar", "Apostar 1 vez cada depósito", False),
        ("Documentos", "Nombre, nacimiento y dirección antes de depositar", False),
        ("Países", "Cuba y Puerto Rico no pueden completar la verificación", False),
    ],
    "band_title": "Antes de depositar en Goated",
    "band": [
        ("Nivel 1 antes del depósito", "Sin nombre, nacimiento y dirección no puedes depositar, retirar ni usar vault."),
        ("35 veces el depósito más el bono", "El bono de primer depósito pide ese rollover. Apuesta máxima 10 USD durante el rollover."),
        ("Cuba y Puerto Rico", "Quienes viven allí no pueden completar la verificación Nivel 1."),
    ],
    "bonus_title": "El bono de primer depósito de Goated",
    "flow": [
        ("Depositas", "100 USD"),
        ("Recibes de bono", "100 USD"),
        ("Tienes que apostar", "7.000 USD"),
    ],
    "bonus_note": "La contribución es apuesta por (ventaja de la casa / 0,04). Las apuestas deportivas no cuentan. Ayuda del bono, leída el 23 de diciembre de 2026. El rakeback empieza en Bronze 1; la tasa base no está declarada.",
    "dl": [
        ("Cuándo empieza", "Hay que pedirlo a soporte en vivo antes de apostar."),
        ("Dónde se reclama", "Con soporte en vivo, antes de apostar."),
        ("Qué no cuenta", "Las apuestas deportivas. Apuesta máxima 10 USD durante el rollover."),
    ],
    "pays_title": "Depositar y retirar en tu moneda",
    "pays": [],
    "pays_none": "Goated no declara métodos de pago locales de LatAm. Lista cripto: USDC en Ethereum, Solana y BNB Smart Chain; USDT en Ethereum, Solana, Tron y BNB Smart Chain; BTC, ETH, SOL, XRP con tag, TRX, LTC y BNB. Si no tienes cripto, Onramper permite pagar con tarjeta o transferencia. Cada retiro pide el código de dos factores. La comisión de red se cobra aparte. Ayuda leída el 23 de diciembre de 2026.",
    "pays_warn": False,
    "steps_title": "Qué te piden para verificar la cuenta",
    "steps": [
        ("1", "Nombre legal, fecha de nacimiento y dirección, antes de depositar"),
        ("2", "Documento de identidad, solo si el equipo lo pide"),
        ("3", "Comprobante de domicilio, solo si el equipo lo pide"),
        ("4", "Los retiros se pausan hasta aprobar"),
    ],
    "steps_note": "Ayuda de verificación, leída el 23 de diciembre de 2026.",
    "promo": {
        "k": "Promo abierta",
        "title": "Dana Race",
        "body": "Pozo de 1.000.000 USD en USDC entre los 1.000 primeros. Termina el 4 de febrero. 10:00 de México, 11:00 de Colombia y Perú, 13:00 de Argentina. Cierre publicado: 4 feb 2027 16:00 UTC. No cuentan las apuestas deportivas ni el saldo de promociones.",
        "href": "/actualidad/#lobby-goated-dana-race-2026-12-23",
    },
    "faqs": [
        (
            "¿Qué licencia publica Goated?",
            "Los términos nombran a Mirai Kaze Ltd, registro 16180, y la licencia de Anjouan ALSI-202411063-FI2. El registro oficial, consultado el 24 de diciembre de 2026, la lista como válida. Una licencia de Anjouan no es una licencia local de tu país. +18.",
        ),
        (
            "¿Goated pide documentos antes del primer depósito?",
            "Sí. Según la ayuda, leída el 23 de diciembre de 2026, el Nivel 1 (nombre legal, fecha de nacimiento y dirección) es obligatorio antes de depositar, retirar o usar vault. El Nivel 2 y el Nivel 3 solo si el equipo lo pide.",
        ),
        (
            "¿Hay métodos de pago locales de LatAm?",
            "No declarado en la ayuda de Goated, leída el 23 de diciembre de 2026. La ayuda lista cripto y compra con tarjeta vía Onramper.",
        ),
        (
            "¿Cuánto hay que apostar antes de retirar?",
            "Según la ayuda de coin mixing, leída el 23 de diciembre de 2026, hay que apostar el 100 % de cada depósito antes de retirar o enviar propinas.",
        ),
        (
            "¿Qué pierdo si cierro mi cuenta de Goated?",
            'Las recompensas, los bonos y lo que quede en el "Rewards Vault". El cierre es permanente. Retira tu saldo primero y después escribe al chat en vivo. Si cierras por un problema con el juego, dilo, para que apliquen la autoexclusión permanente. Ayuda del 13 de noviembre de 2026.',
        ),
    ],
    "more": [
        "Licencia: el registro muestra como fecha de vencimiento el 3 nov 2027.",
        "Empresa: Mirai Kaze Ltd, registro 16180, Hamchako, Mutsamudu, Anjouan.",
        "El 21 de diciembre de 2026 Dana White anunció la compra. El precio, el vendedor y el porcentaje no se revelaron.",
        "Bloqueo por IP en Estados Unidos, Reino Unido, Australia, Países Bajos y España. México, Colombia, Perú, Chile, Argentina, Brasil, Uruguay, Ecuador y Venezuela no aparecen en la lista de jurisdicciones restringidas para verificación Nivel 1. Que un país no figure no es una licencia local.",
        "Sportsbook: el sitio lista Sports. Catálogo: originales, slots y casino en vivo.",
        "Idiomas de la ayuda y el sitio: inglés, japonés, portugués y ruso. No hay interfaz en español.",
        "Rakeback: boosts +15 % por 24 h al registrarse, +20 % por 72 h con código referido, +10 % por 1 h tras el bono diario, semanal o mensual. Lossback estándar de 5 % desde Platinum.",
        'Guía: <a href="/guias/goated-casino/">Goated Casino: licencia, países, documentos y retiro</a>.',
        LAW,
        WARN_TEXT,
    ],
    "sources": [
        ("https://www.goated.com/", "goated.com", "leído el 23 de diciembre de 2026"),
        ("https://www.goated.com/policies/terms", "Términos", "leídos el 23 de diciembre de 2026"),
        ("https://www.goated.com/help/article/19194853-where-can-i-play-on-goated", "Ayuda: países", "leída el 23 de diciembre de 2026"),
        ("https://www.goated.com/help/article/9378854-deposits-and-withdrawals-on-goated", "Ayuda: depósitos", "leída el 23 de diciembre de 2026"),
        (ANJOUAN, "Registro de Anjouan", "consultado el 24 de diciembre de 2026"),
        (WARN_URL, "Aviso de Brasil", "25 de noviembre de 2026"),
        (BNLDATA, "BNLData, MP 1.394/2026", "24 de diciembre de 2026"),
        ("https://www.goated.com/help/article/9378846-responsible-gaming-self-exclusion-account-closure", "Cierre y autoexclusión", "ayuda del 13 de noviembre de 2026"),
    ],
}


OTHERS = [
    ("rainbet", "Rainbet"),
    ("shuffle", "Shuffle"),
    ("stake", "Stake"),
    ("cloudbet", "Cloudbet"),
    ("roobet", "Roobet"),
    ("duelbits", "Duelbits"),
    ("goated", "Goated"),
]


def facts_html(rows: list[tuple[str, str, bool]], link_paises: bool = False) -> str:
    bits = []
    for label, value, copper in rows:
        cls = "big no" if copper else "big"
        shown = countries(value, "México", "Colombia", "Chile", "Perú") if link_paises and label == "Países" else e(value)
        bits.append(
            f'<div class="row"><div class="k">{e(label)}</div><div class="{cls}">{shown}</div></div>'
        )
    return f'<aside class="card c-facts">{"".join(bits)}</aside>'


def pay_card(item, link_title: bool = False, link_body: tuple[str, ...] = ()) -> str:
    if isinstance(item, dict):
        rows = "".join(
            f'<div class="c-pay-row"><dt>{e(label)}</dt><dd>{e(value)}</dd></div>'
            for label, value in item["rows"]
        )
        source = f'<p class="c-pay-src">{e(item["source"])}</p>' if item.get("source") else ""
        title = mx(item["title"]) if link_title else e(item["title"])
        return (
            f'<article class="card c-pay"><h3>{title}</h3>'
            f'<dl class="c-pay-rows">{rows}</dl>{source}</article>'
        )
    title, text = item
    heading = mx(title) if link_title else e(title)
    body = countries(text, *link_body) if link_body else e(text)
    return f'<article class="card c-pay"><h3>{heading}</h3><p>{body}</p></article>'


def render_body(slug: str, name: str, canal_html: str) -> str:
    data = LAYOUTS[slug]
    first = ""
    if data.get("first"):
        first = f'<p class="c-first no">{e(data["first"])}</p>'
    band_bits = []
    for i, (title, text) in enumerate(data["band"]):
        if slug == "stake" and i == 0:
            shown = countries(text, "México", "Colombia", "Perú")
        elif slug == "roobet" and i == 2:
            shown = countries(text, "México", "Colombia", "Chile", "Perú")
        else:
            shown = e(text)
        band_bits.append(
            f"<div><h3>{e(title)}</h3><p>{shown}</p></div>"
        )
    band = "".join(band_bits)
    after = ""
    for title, text in data.get("after_band") or []:
        after += f'<section class="c-ask wrap"><h2>{e(title)}</h2><p>{e(text)}</p></section>'
    flow = "".join(
        f'<div class="bar"><span>{e(left)}</span><b>{e(right)}</b></div>'
        for left, right in data["flow"]
    )
    warn_box = ""
    if data.get("bonus_warn"):
        warn_box = f'<p class="c-warn">{e(data["bonus_warn"])}</p>'
    bonus_after = ""
    for title, text in data.get("bonus_after") or []:
        if title:
            bonus_after += f'<p class="c-note"><strong>{e(title)}</strong></p>'
        bonus_after += f'<p class="c-note">{e(text)}</p>'
    dl = "".join(
        f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in data["dl"]
    )
    dl_html = f'<dl class="c-dl">{dl}</dl>' if data["dl"] else ""
    extra_pay = ""
    if data.get("pays_extra"):
        extra_pay = f'<p class="c-note">{e(data["pays_extra"])}</p>'
    if data["pays"]:
        cards = []
        for item in data["pays"]:
            title = item["title"] if isinstance(item, dict) else item[0]
            text = "" if isinstance(item, dict) else item[1]
            cards.append(
                pay_card(
                    item,
                    link_title=(slug == "shuffle" and title == "México"),
                    link_body=(
                        ("México", "Colombia", "Chile")
                        if slug == "cloudbet" and "SPEI en México" in text
                        else ("México", "Colombia", "Chile", "Perú")
                        if slug == "rainbet" and text.startswith("AstroPay:")
                        else ()
                    ),
                )
            )
        pays = '<div class="c-pays">' + "".join(cards) + "</div>"
    else:
        shown_none = countries(data["pays_none"], "Chile") if slug == "stake" else e(data["pays_none"])
        pays = f'<p class="c-note">{shown_none}</p>{extra_pay}'
        extra_pay = ""
    if data["pays"]:
        if slug == "shuffle":
            shown_none = countries(data["pays_none"], "Colombia", "Chile", "Perú")
        elif slug == "cloudbet":
            shown_none = countries(data["pays_none"], "Perú")
        else:
            shown_none = e(data["pays_none"])
        pays_none = f'<p class="c-no">{shown_none}</p>'
    else:
        pays_none = ""
    pays_warn = warn() if data.get("pays_warn") else ""
    if data.get("steps"):
        steps = '<ol class="c-steps">' + "".join(
            f'<li><span class="n">{e(n)}</span>{e(text)}</li>' for n, text in data["steps"]
        ) + "</ol>"
    else:
        steps = '<ul class="c-plain">' + "".join(
            f"<li>{e(item)}</li>" for item in data["steps_list"]
        ) + "</ul>"
    steps_note = f'<p class="c-note">{e(data["steps_note"])}</p>' if data.get("steps_note") else ""
    promo = data.get("promo")
    lic = LICENSES[slug]
    license_bits = [
        '<article class="card"><h3>Licencia</h3>',
        f'<p><a href="{e(lic["href"])}" target="_blank" rel="noopener">{e(lic["line"])}</a></p>',
        f'<p>{e(lic["who"])}</p>',
    ]
    if lic.get("note"):
        license_bits.append(f'<p>{e(lic["note"])}</p>')
    license_bits.append(f"<p>{e(OFFSHORE)}</p></article>")
    license_card = "".join(license_bits)
    if promo:
        promo_card = (
            f'<article class="card"><p class="k">{e(promo["k"])}</p>'
            f'<h3>{e(promo["title"])}</h3><p>{e(promo["body"])}</p>'
            f'<p><a href="{e(promo["href"])}">Ver en Actualidad</a></p></article>'
        )
        pair = f'<div class="c-2">{promo_card}{license_card}</div>'
    else:
        pair = f'<div class="c-2">{license_card}</div>'
    faqs = "".join(
        f'<details class="f"><summary>{e(q)}</summary><div class="answer"><p>{e(ans)}</p></div></details>'
        for q, ans in data["faqs"]
    )
    more_bits = []
    for item in data["more"]:
        if slug == "goated" and item.startswith("Bloqueo por IP"):
            more_bits.append(f"<p>{countries(item, 'México', 'Colombia', 'Perú', 'Chile')}</p>")
        elif item.startswith("<") or item.startswith("Guía") or item.startswith("Guías") or "href=" in item:
            more_bits.append(f"<p>{item}</p>")
        else:
            more_bits.append(f"<p>{e(item)}</p>")
    more = "".join(more_bits)
    sources = "<ul>" + "".join(
        f"<li>{a(href, label)}, {e(note)}.</li>" for href, label, note in data["sources"]
    ) + "</ul>"
    others = "".join(
        f'<a href="/casinos/{s}/">{e(n)}</a>' for s, n in OTHERS if s != slug
    )
    return f"""
    <div class="wrap">
      {first}
      <div class="c-top">
        <div>
          <p class="c-crumb"><a href="/">Inicio</a> / <a href="/casinos/">Casinos</a> / {e(name)}</p>
          <h1>{e(H1[slug])}</h1>
          <p class="c-lede">{e(data["lede"])}</p>
          <p class="c-rev">{e(data["rev"])}</p>
        </div>
        {facts_html(data["facts"], link_paises=(slug == "duelbits"))}
      </div>
    </div>
    <section class="band c-b1">
      <div class="wrap">
        <h2>{e(data["band_title"])}</h2>
        <div class="c-3">{band}</div>
      </div>
    </section>
    {after}
    <div class="wrap">
      <section class="c-sec c-rake-sec" id="bono">
        <h2>{e(data["bonus_title"])}</h2>
        <div class="c-rake">
          <div>
            <div class="c-flow">{flow}</div>
            <p class="c-note">{e(data["bonus_note"])}</p>
            {bonus_after}
            {warn_box}
          </div>
          {dl_html}
        </div>
      </section>
      <section class="c-sec" id="plata">
        <span id="como-retirar"></span>
        <h2>{e(data["pays_title"])}</h2>
        {pays}
        {pays_none}
        {extra_pay}
        {pays_warn}
      </section>
      <section class="c-sec">
        <h2>{e(data["steps_title"])}</h2>
        {steps}
        {steps_note}
      </section>
      <section class="c-sec">
        {pair}
      </section>
      <section class="end" id="faq">
        <div>
          <h2>Preguntas</h2>
          {faqs}
        </div>
        {canal_html}
      </section>
      <details class="more">
        <summary>Más detalles</summary>
        <div class="fold-body">{more}</div>
      </details>
      <details class="more" id="fuentes">
        <summary>Fuentes y fechas</summary>
        <div class="fold-body">{sources}</div>
      </details>
      <section class="c-sec">
        <h2>Mira otro casino</h2>
        <div class="c-oth">{others}</div>
        <p class="c-oth-more"><a href="/casinos/">Comparar los 7 casinos</a></p>
      </section>
    </div>
"""

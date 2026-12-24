#!/usr/bin/env python3
"""New layout for the seven casino fichas. Facts stay those already published."""

from __future__ import annotations

import html

WARN_URL = "https://www.gov.br/saude/pt-br/assuntos/saude-de-a-a-z/s/saude-mental/nao-aposte-sua-saude"
WARN_TEXT = (
    "Atención (25 nov 2026): el Ministerio de Salud de Brasil indica que la "
    "MP 1.394/2026 prohíbe casinos y apuestas online en todo el país."
)
OFFSHORE = "Una licencia offshore no es una licencia local de tu país."
LAW = "Revisar la ley local es responsabilidad tuya. +18."


def e(text: str) -> str:
    return html.escape(text, quote=True)


def a(href: str, label: str) -> str:
    return f'<a href="{e(href)}" target="_blank" rel="noopener">{e(label)}</a>'


def warn() -> str:
    return f'<p><a href="{WARN_URL}" target="_blank" rel="noopener">{e(WARN_TEXT)}</a></p>'


# Newest reading or promo date already published on each ficha.
UPDATED = {
    "rainbet": "2026-12-23",
    "shuffle": "2026-12-22",
    "stake": "2026-10-31",
    "cloudbet": "2026-12-23",
    "roobet": "2026-10-31",
    "duelbits": "2026-11-25",
    "goated": "2026-12-23",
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
    "rev": "Rakeback leído el 28 de septiembre de 2026. Documentos, el 25 de septiembre de 2026. SPEI, el 22 de octubre de 2026. Solo para mayores de 18.",
    "facts": [
        ("Bono", "5 % de rakeback, de la ventaja de la casa", False),
        ("Antes de retirar", "Apostar 1 vez el depósito", False),
        ("Documentos", "Antes del primer retiro", False),
        ("Países", "Dato sin confirmar", False),
    ],
    "band_title": "Antes de depositar en Shuffle",
    "band": [
        ("Piden documento para retirar", "Los términos piden pasaporte, DNI o licencia antes del primer retiro."),
        ("Hay que apostar el depósito", "La ayuda de coin-mixing pide apostar 1 vez el depósito antes de retirar."),
        ("Países: dato sin confirmar", "En esta ficha no hay una lista de países de Latinoamérica leída en Shuffle."),
    ],
    "bonus_title": "El rakeback de Shuffle",
    "flow": [
        ("Apuestas, en un juego con 2 % de ventaja", "1.000 USDT"),
        ("La casa espera ganar", "20 USDT"),
        ("Shuffle te devuelve", "1 USDT"),
    ],
    "bonus_note": "El 5 % es de la ventaja de la casa, no del depósito. Es efectivo, en casino, no en deportes. No es un bono que iguala tu depósito. Las bases de un bono de primer depósito no están publicadas.",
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
            "source": "Ayuda actualizada el 14 de octubre de 2026, leída el 15 de octubre de 2026.",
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
            "source": "Ayuda, artículo 17684669, leída el 22 de octubre de 2026.",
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
    "promo": {
        "k": "Promo abierta",
        "title": "Gates of Waifu 2500",
        "body": "Pozo de 20.000 USD para los 1.000 mejores multiplicadores. Termina el 27 de diciembre. 18:00 de México, 19:00 de Colombia y Perú, 21:00 de Argentina. Cierre publicado: 28 dic 00:00 UTC. Exige rango Wood o superior. No aclara si el premio es efectivo o bono.",
        "href": "/actualidad/#lobby-shuffle-gates-of-waifu-2500-2026-12-22",
    },
    "license": "Curaçao Gaming Authority, OGL/2024/1337/0628, Natural Nine B.V. (160998). /info/license dice Gaming Control Board; los términos y el certificado CGA dicen Gaming Authority. Certificado Active.",
    "faqs": [
        (
            "¿El rakeback de Shuffle es un bono de bienvenida con rollover?",
            "No. La ayuda, leída el 28 de septiembre de 2026, dice 5 % de la ventaja de la casa en efectivo, en juegos de casino, no en deportes, y no es un bono que iguala tu depósito. Las bases de un bono de primer depósito con rollover no están publicadas.",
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
    ],
    "more": [
        "Empresa: Natural Nine B.V. (160998), Korporaalweg 10, Willemstad. Declarado en /info/license, términos y página de inicio.",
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
        ("https://help.shuffle.com/en/articles/8528228-shuffle-level-up-bonus", "Level Up", "promo terminada el 2 de noviembre de 2026"),
        ("https://shuffle.com/promotions/level-up", "Promo Level Up", "terminó el 2 de noviembre de 2026"),
        ("https://help.shuffle.com/en/articles/17684669-how-to-deposit-and-withdraw-with-spei", "SPEI / MXN", "leído el 22 de octubre de 2026"),
        (
            "https://cert.cga.cw/certificate?id=ZXlKcGRpSTZJazlqWkhKRk1ETnNlVWh1TUVGNlRVZGFjMUpLZDFFOVBTSXNJblpoYkhWbElqb2llbWQ1Y0ROUlRXeE5ZbFp1UzJWM1ZUTlJOelp2VVQwOUlpd2liV0ZqSWpvaVlqWm1NelJrWkRjeE9UWmtOakEwTURJMU9XRXlNVEJtWkdJMU1tTmtZalppWlRNeFpqSmxOMkZqTWpsbU5HSTJOVEprWXpVNVpXRXhPVE5oWWprMk55SXNJblJoWnlJNklpSjk%3D",
            "Certificado CGA",
            "Active",
        ),
        (WARN_URL, "Aviso de Brasil", "25 de noviembre de 2026"),
    ],
}

LAYOUTS["stake"] = {
    "first": "No acepta Argentina, Colombia, México ni Perú.",
    "lede": "El bono de bienvenida publicado es rakeback de 3,5 % de la ventaja de la casa, con código. Los términos listan esos cuatro países como jurisdicciones prohibidas.",
    "rev": "Términos leídos el 30 de octubre de 2026. Ayuda del bono de bienvenida, el 24 de agosto de 2026. Certificado, el 31 de octubre de 2026. Solo para mayores de 18.",
    "facts": [
        ("Bono", "3,5 % de rakeback, con código", False),
        ("Antes de retirar", "Apostar 1 vez el depósito", False),
        ("Documentos", "Pasaporte, DNI o licencia. No confirmamos cuándo", False),
        ("Países", "No acepta Argentina, Colombia, México ni Perú", True),
    ],
    "band_title": "Antes de depositar en Stake",
    "band": [
        ("Cuatro países de la región no pueden usarlo", "Los términos §14.3 listan Argentina, Colombia, México y Perú como jurisdicciones prohibidas."),
        ("Chile bloqueó stake.com", "El 1 de septiembre de 2026 Subtel ordenó bloquear stake.com junto con otros 41 sitios."),
        ("No confirmamos cuándo piden documento", "La ayuda lista pasaporte, DNI o licencia. El momento no quedó confirmado el 25 de septiembre de 2026."),
    ],
    "bonus_title": "El rakeback de Stake",
    "flow": [
        ("Apuestas, en un juego con 2 % de ventaja", "1 BTC"),
        ("La casa espera ganar", "0,02 BTC"),
        ("Stake te devuelve", "0,0007 BTC"),
    ],
    "bonus_note": "El bono de bienvenida desbloquea rakeback Bronze, 3,5 % de la ventaja de la casa, con un código. No es un bono que iguala tu depósito. La ayuda da un ejemplo de 30 veces para un bono de depósito y no fija ese producto como bono de bienvenida.",
    "dl": [
        ("Cuándo empieza", "Con el código del bono de bienvenida, según la ayuda del 24 de agosto de 2026."),
        ("Qué no cuenta", "No es un bono que iguala tu depósito con rollover fijo."),
    ],
    "pays_title": "Depositar y retirar en tu moneda",
    "pays": [],
    "pays_none": "México, Colombia, Perú y Argentina: no encontramos un método de pago en moneda local, y los cuatro están prohibidos en Stake.com. Chile: stake.com está bloqueado por orden de Subtel. La ayuda de tarjetas lista otras monedas de la región: Costa Rica, Guatemala, Honduras, Jamaica, Nicaragua, Trinidad y Tobago, y dólares en Ecuador, Panamá, Paraguay, República Dominicana, El Salvador y Uruguay. Lectura del 15 de octubre de 2026. Pagar en moneda local no es una licencia local.",
    "pays_warn": False,
    "steps_title": "Qué te piden para verificar la cuenta",
    "steps": None,
    "steps_list": [
        "Pasaporte, o",
        "DNI de ambos lados, o",
        "Licencia de ambos lados.",
        "Foto y vigencia de al menos 3 meses. Ayuda del 24 de agosto de 2026. Cuándo lo exigen: dato sin confirmar, 25 de septiembre de 2026.",
    ],
    "steps_note": "",
    "promo": None,
    "license": "Certificado CGA: Medium Rare N.V. (145353), OGL/2024/1451/0918, Active, otorgado el 09/06/2025. El pie del sitio nombra a Medium Rare N.V. y no muestra número de licencia, leído el 31 de octubre de 2026.",
    "faqs": [
        (
            "¿El bono de bienvenida de Stake es un bono que iguala tu depósito?",
            "No, en lo publicado en la ayuda del 24 de agosto de 2026. El bono de bienvenida desbloquea rakeback Bronze: 3,5 % de la ventaja de la casa, con un código. El rollover de un bono de depósito varía; la ayuda da un ejemplo de 30 veces y no fija un bono que iguala tu depósito.",
        ),
        (
            "¿De dónde sale la licencia si el pie del sitio no la muestra?",
            "Del certificado CGA de stake.com: Medium Rare N.V. (145353), OGL/2024/1451/0918, otorgado el 09/06/2025, estado Active. El pie del sitio nombra a Medium Rare N.V. y su número de registro 145353, pero no un número de licencia, leído el 31 de octubre de 2026.",
        ),
        (
            "¿Cuándo piden el documento?",
            "La ayuda de Proof of Identity lista pasaporte, documento nacional de ambos lados o licencia de ambos lados, con foto y vigencia de al menos 3 meses, el 24 de agosto de 2026. En qué momento lo exigen: dato sin confirmar, 25 de septiembre de 2026.",
        ),
        (
            "¿Stake.com acepta Argentina, Colombia, México o Perú?",
            "No. Los términos de Stake.com, §14.3, leídos el 30 de octubre de 2026, listan esos cuatro países como jurisdicciones prohibidas. Stake.com no es el sitio de PBA, ni stake.mx, ni stake.com.co, ni stake.pe.",
        ),
    ],
    "more": [
        "Sportsbook declarado en la ayuda. No pudimos leer stake.com/sports el 3 de octubre de 2026.",
        "Antes de retirar hay que apostar el 100 % del depósito, en cripto y en moneda local, ayuda del 24 de agosto de 2026. En cripto no hay plazo en horas. En moneda local, la ayuda habla de hasta 3 días hábiles.",
        'Stake.com no es el sitio de PBA ni los sitios locales. Guía: <a href="/guias/stake-por-pais/">Stake por país</a>.',
        'Guías: <a href="/retiros/">retiros</a>, <a href="/guias/cashback-rakeback-lossback/">cashback, rakeback y lossback</a>.',
        WARN_TEXT,
    ],
    "sources": [
        ("https://stake.com/", "stake.com", "página de inicio"),
        ("https://help.stake.com/en/articles/5091363-how-to-get-my-welcome-offer", "Welcome offer", "ayuda del 24 de agosto de 2026"),
        ("https://help.stake.com/en/articles/5886574-proof-of-identity-acceptable-documentation", "Proof of identity", "24 de agosto de 2026"),
        ("https://help.stake.com/en/articles/5091165-crypto-how-to-make-a-withdrawal", "Retiro cripto", "ayuda"),
        ("https://help.stake.com/en/articles/4915741-crypto-help-with-withdrawals", "Ayuda de retiros cripto", "ayuda"),
        ("https://help.stake.com/en/articles/4929043-what-is-a-wager-requirement-for-crypto", "Apuesta en cripto", "100 % del depósito"),
        ("https://help.stake.com/en/articles/8226254-is-there-a-wager-requirement-for-local-currencies", "Apuesta en moneda local", "100 % del depósito"),
        ("https://help.stake.com/en/articles/9609744-what-is-a-deposit-bonus-requirement", "Bono de depósito", "ejemplo de 30 veces"),
        ("https://www.subtel.gob.cl/subtel-ordena-bloqueo-de-42-sitios-de-apuestas-online/", "Subtel: bloqueo de 42 sitios", "1 de septiembre de 2026"),
        (
            "https://cert.cga.cw/certificate?id=ZXlKcGRpSTZJbkJtT0dKb04zWTRhbmc1VERsd1RXTTRRMjVHZDNjOVBTSXNJblpoYkhWbElqb2lSVEJwU2t0emJYSm9LMUkzYm04NVVqSkZRMnRxZHowOUlpd2liV0ZqSWpvaVpEWm1NV0kwT1dNeE9XVmpaVFkyTnpFd01HVmpPV1V4WmpWaU5qRm1NVEprWXpjd05tTTJaamczWkdNM1pHSXdaVEl6T1RFeVlUSXlOell6TnpJNVpTSXNJblJoWnlJNklpSjk%3D",
            "Certificado CGA",
            "Active, leído el 31 de octubre de 2026",
        ),
        (WARN_URL, "Aviso de Brasil", "25 de noviembre de 2026"),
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
            "AstroPay: Argentina, Chile, Colombia, Ecuador, México y Uruguay. Perú no figura. Mínimo 50, sin moneda aclarada. Comisión 0,5 %. Cuenta AstroPay activa. Leído el 23 de diciembre de 2026.",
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
    "license": "Registro de anjouangaming.com: Rain Group Ltd, ALSI-152406029-FI2, estado valid, vencimiento 13 jun 2027, leído el 23 de diciembre de 2026. Observación del registro, no confirmación de validez jurídica.",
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
        "Los términos §4.1.3, leídos el 23 de diciembre de 2026, restringen Estados Unidos, Francia, Países Bajos, Australia, Austria, Alemania, Reino Unido y España, con sus territorios donde aplica. Ningún país de Latinoamérica está nombrado.",
        "Sportsbook declarado en la página de inicio y en /sportsbook. Lectura del 3 de octubre de 2026.",
        "FAQ del 25 de septiembre de 2026: BTC, ETH, LTC, XRP, SOL, TRX, BNB, USDT, USDC. Redes: dato sin confirmar, 3 de octubre de 2026.",
        "Sin comisión de retiro si el depósito se apostó al menos una vez; el doble si tomaste una promoción, términos §8.2. El retiro en cripto no cobra comisión de transacción, solo la de la red.",
        'Guías: <a href="/guias/rainbet-por-pais/">Rainbet en Colombia</a>, <a href="/guias/rainbet-que-se-puede-verificar/">licencia y dueño de Rainbet</a>, <a href="/retiros/">retiros</a>.',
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
        (WARN_URL, "Aviso de Brasil", "25 de noviembre de 2026"),
    ],
}

LAYOUTS["cloudbet"] = {
    "lede": "El paquete de bienvenida de Cloudbet llega hasta 2.500 USD en 30 días, con 10 % de rakeback en casino y cash drops, y no incluye giros gratis. Revisar la ley local es responsabilidad tuya. +18.",
    "rev": "Bono, giros, documentos, pagos y países leídos el 23 de diciembre de 2026. Solo para mayores de 18.",
    "facts": [
        ("Bono", "Hasta 2.500 USD en 30 días", False),
        ("Antes de retirar", "Apostar el depósito. Sus páginas no coinciden en cuánto", False),
        ("Documentos", "Al llegar a 2.200 USD depositados", False),
        ("Países", "Excluye Cuba", False),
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
        ("El resto al calendario, reclamar en 24 horas", "Una parte al saldo"),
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
            "Depósitos en cripto. Sin cripto, Swapped: SPEI en México, PSE en Colombia, Khipu o Webpay en Chile. Leído el 23 de diciembre de 2026.",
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
    "license": "Curaçao Gaming Authority, OGL/2024/328/0599, Halcyon Super Holdings B.V. (148526). Ayuda de licencias, leída el 23 de diciembre de 2026.",
    "faqs": [
        (
            "¿Puedo depositar en Cloudbet en moneda local?",
            "Según su ayuda de métodos de pago, leída el 23 de diciembre de 2026, Cloudbet acepta depósitos en cripto. Si no tienes cripto, la compra pasa por Swapped. SPEI en México, PSE en Colombia, Khipu o Webpay en Chile. Argentina y Perú no figuran. +18.",
        ),
        (
            "¿Qué licencia publica Cloudbet?",
            "La ayuda de licencias, leída el 23 de diciembre de 2026, nombra Curaçao Gaming Authority, OGL/2024/328/0599, Halcyon Super Holdings B.V. (148526). Una licencia offshore no es una licencia local de tu país. +18.",
        ),
        (
            "¿Cloudbet pide documentos para retirar?",
            "Sin nivel 2, la ayuda leída el 23 de diciembre de 2026 publica topes de 2.200 USD en depósitos acumulados y 2.200 USD de retiro por día. Los términos, §21.1.5, exigen verificar al llegar a 2.200 USD depositados.",
        ),
        (
            "¿Desde qué países restringe Cloudbet el registro?",
            "Los términos, §7.1.3, y la ayuda de jurisdicciones, leídos el 23 de diciembre de 2026, nombran a Cuba entre los países de habla hispana de Latinoamérica. Revisar la ley local es responsabilidad tuya. +18.",
        ),
    ],
    "more": [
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
        ("https://www.cloudbet.com/es/support/articles/103215-se-requiere-un-minimo-de-deposito", "Depósito mínimo", "ayuda en español, 23 de noviembre de 2026"),
        ("https://www.cloudbet.com/es/support/articles/103336-cual-es-la-apuesta-minima", "Apuesta mínima", "ayuda en español, 23 de noviembre de 2026"),
        (WARN_URL, "Aviso de Brasil", "25 de noviembre de 2026"),
    ],
}

LAYOUTS["roobet"] = {
    "lede": "Roobet publica rakeback al instante y, al registrarte, un 10 % extra durante 24 horas. Revisar la ley local es responsabilidad tuya. +18.",
    "rev": "Bono, documentos y métodos leídos el 30 de septiembre de 2026. Licencia, el 31 de octubre de 2026. Solo para mayores de 18.",
    "facts": [
        ("Bono", "Rakeback al instante y 10 % extra por 24 horas", False),
        ("Antes de retirar", "Dato sin confirmar", False),
        ("Documentos", "Pasaporte, licencia u otro documento. No confirmamos cuándo", False),
        ("Países", "Dato sin confirmar", False),
    ],
    "band_title": "Antes de depositar en Roobet",
    "band": [
        ("El retiro no tiene un requisito publicado aquí", "En esta ficha el requisito para retirar sigue como dato sin confirmar."),
        ("Documentos de nivel 2, sin umbral", "Piden pasaporte, licencia o documento de gobierno. Cuándo lo exigen: dato sin confirmar."),
        ("Nicaragua está restringido", "Nicaragua figura entre los territorios restringidos. Varios proveedores bloquean juegos en países de la región."),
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
            "Comisiones fiat",
            "1 % en todos los depósitos FIAT exitosos, términos 9.7. Si llegas a 10 o más retiros fiat en 30 días, 2 % por cada retiro adicional, incluido el décimo, términos 10.8. El proveedor puede cobrar lo suyo, 9.3. Lectura del 15 de octubre de 2026.",
        ),
    ],
    "pays_none": "México, Chile, Colombia y Perú: no encontramos un artículo de moneda local, búsqueda del 15 de octubre de 2026. También hay compra de cripto vía Swapped. Pagar en moneda local no es una licencia local.",
    "pays_warn": False,
    "steps_title": "Qué te piden para verificar la cuenta",
    "steps": None,
    "steps_list": [
        "Nivel 2: pasaporte, licencia de conducir o documento de gobierno.",
        "Captura de frente y dorso.",
        "Ese artículo no da un umbral. Cuándo lo exigen: dato sin confirmar, 3 de octubre de 2026.",
        "Ayuda de nivel 2, del 23 de julio de 2026.",
    ],
    "steps_note": "",
    "promo": None,
    "license": "Curaçao, OGL/2024/687/0427, Raw Entertainment B.V. (157205), según sus términos y el pie de su home, leídos el 31 de octubre de 2026. Sin captura del registro del regulador.",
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
            "Según sus términos (§1) y el pie de su home, verificados el 31 de octubre de 2026, Raw Entertainment B.V. tiene licencia del Gobierno de Curaçao, OGL/2024/687/0427. Es lo que declara el operador; no tenemos captura del registro del regulador de Curaçao para ese número. Una licencia offshore no es una licencia local de tu país. +18.",
        ),
        (
            "¿Puedo depositar en moneda local?",
            "En Argentina la ayuda describe transferencia bancaria con DNI. México, Chile, Colombia y Perú: no encontramos un artículo de moneda local. El retiro de esta ficha sigue como dato sin confirmar.",
        ),
    ],
    "more": [
        "Nicaragua figura entre los territorios restringidos, términos 3.5 y ayuda del 25 de agosto de 2026.",
        "Varios proveedores de juegos bloquean países de la región: Argentina, a veces solo algunas provincias, Chile, Colombia, Ecuador, México, Perú y Uruguay. Ayuda del 1 de septiembre de 2026. Eso limita juegos, no necesariamente la cuenta.",
        "Heat Check terminó. El encabezado decía 4 de noviembre y los términos 3 de noviembre, sin zona horaria.",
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
        ("https://roobet.com/promotions/nba-heat-check", "Heat Check", "promo terminada"),
        (WARN_URL, "Aviso de Brasil", "25 de noviembre de 2026"),
    ],
}

LAYOUTS["duelbits"] = {
    "lede": "Duelbits es un casino cripto con licencia de Curaçao. Las cifras de rakeback de su ayuda no coinciden. Antes de retirar hay que apostar el 10 % del depósito.",
    "rev": "Licencia, métodos y países leídos el 24 de octubre de 2026. Términos de retiro, el 25 de noviembre de 2026. Solo para mayores de 18.",
    "facts": [
        ("Bono", "Rakeback. Sus cifras no coinciden", False),
        ("Antes de retirar", "Apostar el 10 % del depósito", False),
        ("Documentos", "Cerca de 2.000 EUR acumulados, o en cualquier momento", False),
        ("Países", "Acepta México, Argentina, Colombia, Chile y Perú", False),
    ],
    "band_title": "Antes de depositar en Duelbits",
    "band": [
        ("Las cifras de rakeback no coinciden", "La ayuda dice 5 % por ventana y, a la vez, un máximo recurrente del 25 %. No elegimos una cifra."),
        ("Retiros solo en cripto", "No hay método en pesos mexicanos ni argentinos. MXN, ARS y CLP solo se muestran como moneda de referencia."),
        ("Pueden pedir documentos en cualquier momento", "El control reforzado llega cerca de 2.000 EUR acumulados, o cuando Duelbits lo pida."),
    ],
    "bonus_title": "El rakeback de Duelbits",
    "flow": [
        ("Ayuda Fast Facts, en cada ventana: instantáneo, diario, semanal y mensual", "5 %"),
        ("La misma ayuda: máximo recurrente", "25 %"),
        ("Otro artículo reparte distinto", "Las ventanas no cuadran"),
    ],
    "bonus_note": "Sus páginas no coinciden. No publicamos un multiplicador de bono. Un bono de bienvenida en giros viene de una fuente de terceros y no lo leímos en Duelbits. El programa VIP se llama Ace's Lounge. Lectura del 24 de octubre de 2026.",
    "dl": [
        ("Qué no cuenta", "No adoptamos una cifra de rakeback mientras las páginas no coincidan."),
    ],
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
    "license": "Curaçao Gaming Authority, OGL/2024/1507/0838, Liquid Entertainment N.V. (153298). Certificado: activa, otorgada el 01/11/2024, leído el 24 de octubre de 2026.",
    "faqs": [
        (
            "¿Qué licencia publica Duelbits?",
            "El certificado de la Curaçao Gaming Authority muestra la licencia OGL/2024/1507/0838 como activa, otorgada el 01/11/2024 a Liquid Entertainment N.V. (153298). Es una licencia de Curaçao. Una licencia offshore no es una licencia local de tu país. +18.",
        ),
        (
            "¿Hay depósito en pesos de México o Argentina?",
            "No hay un método fiat de México ni de Argentina en la lista verificada el 24 de octubre de 2026. MXN, ARS y CLP solo se muestran como moneda de referencia. El depósito fiat, cuando existe, es una compra de cripto con un tercero. Los retiros son solo en cripto.",
        ),
        (
            "¿En qué países no se puede usar?",
            "Según el centro de ayuda (artículo 16451925), la lista de países restringidos incluye, entre otros, Estados Unidos, Reino Unido, España, Francia e Italia. México, Argentina, Colombia, Chile, Perú y Brasil figuran como aceptados. Que acepte un país no es una licencia local. Atención (25 nov 2026): el Ministerio de Salud de Brasil indica que la MP 1.394/2026 prohíbe casinos y apuestas online en todo el país.",
        ),
        (
            "¿Cuánto hay que apostar antes de retirar?",
            "Términos §5.3, leídos el 25 de noviembre de 2026: hay que apostar al menos el 10 % del depósito antes de retirar. Es una condición, no un plazo.",
        ),
    ],
    "more": [
        "Sportsbook declarado en la ayuda Fast Facts. Lectura del 24 de octubre de 2026.",
        "La ayuda dice que los retiros suelen procesarse al instante o en pocos minutos, sujetos a revisiones. Los plazos de los términos §7.3 son solo indicativos.",
        "El saldo se pierde tras 12 meses seguidos sin actividad. No ofrece límites de depósito. Sí ofrece autoexclusión por 1 semana, 1 mes, 6 meses o permanente.",
        "En febrero de 2024 y en septiembre de 2026 hubo incidentes en billeteras de Duelbits; según se informó, los fondos de los jugadores no se vieron afectados.",
        "En duelbits.io, una fuente de terceros nombra una licencia de Anjouan, ALSI-112310013-FI5. La renovación después del 12 de octubre de 2026 no está verificada.",
        "Idiomas: el operador incluye español. El chat en español no está verificado, 24 de octubre de 2026.",
        WARN_TEXT,
    ],
    "sources": [
        ("https://duelbits.com/", "duelbits.com", "página de inicio"),
        ("https://duelbits.com/en/tos", "Términos", "§5.3 y §7.3, 25 de noviembre de 2026"),
        ("https://help.duelbits.io/", "help.duelbits.io", "ayuda, 24 de octubre de 2026"),
        ("https://cert.cga.cw/", "cert.cga.cw", "certificado, 24 de octubre de 2026"),
        (WARN_URL, "Aviso de Brasil", "25 de noviembre de 2026"),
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
    "license": "Anjouan, ALSI-202411063-FI2, Mirai Kaze Ltd. Registro: del 4 nov 2024 al 3 nov 2027, verificado el 23 de diciembre de 2026. Observación del registro, no confirmación de validez jurídica.",
    "faqs": [
        (
            "¿Qué licencia publica Goated?",
            "Los términos nombran a Mirai Kaze Ltd, registro 16180, y la licencia de Anjouan ALSI-202411063-FI2. El registro oficial, verificado el 23 de diciembre de 2026, la lista del 4 nov 2024 al 3 nov 2027. Una licencia de Anjouan no es una licencia local de tu país. +18.",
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
    ],
    "more": [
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
        ("https://anjouangaming.com/license-register/", "Registro de Anjouan", "verificado el 23 de diciembre de 2026"),
        (WARN_URL, "Aviso de Brasil", "25 de noviembre de 2026"),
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


def facts_html(rows: list[tuple[str, str, bool]]) -> str:
    bits = []
    for label, value, copper in rows:
        cls = "big no" if copper else "big"
        bits.append(
            f'<div class="row"><div class="k">{e(label)}</div><div class="{cls}">{e(value)}</div></div>'
        )
    return f'<aside class="card c-facts">{"".join(bits)}</aside>'


def pay_card(item) -> str:
    if isinstance(item, dict):
        rows = "".join(
            f'<div class="c-pay-row"><dt>{e(label)}</dt><dd>{e(value)}</dd></div>'
            for label, value in item["rows"]
        )
        source = f'<p class="c-pay-src">{e(item["source"])}</p>' if item.get("source") else ""
        return (
            f'<article class="card c-pay"><h3>{e(item["title"])}</h3>'
            f'<dl class="c-pay-rows">{rows}</dl>{source}</article>'
        )
    title, text = item
    return f'<article class="card c-pay"><h3>{e(title)}</h3><p>{e(text)}</p></article>'


def render_body(slug: str, name: str, canal_html: str) -> str:
    data = LAYOUTS[slug]
    first = ""
    if data.get("first"):
        first = f'<p class="c-first no">{e(data["first"])}</p>'
    band = "".join(
        f"<div><h3>{e(title)}</h3><p>{e(text)}</p></div>" for title, text in data["band"]
    )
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
    dl = "".join(
        f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in data["dl"]
    )
    if data["pays"]:
        pays = '<div class="c-pays">' + "".join(pay_card(item) for item in data["pays"]) + "</div>"
    else:
        pays = f'<p class="c-note">{e(data["pays_none"])}</p>'
    if data["pays"]:
        pays_none = f'<p class="c-no">{e(data["pays_none"])}</p>'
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
    license_card = (
        f'<article class="card"><h3>Licencia</h3><p>{e(data["license"])}</p>'
        f"<p>{e(OFFSHORE)}</p></article>"
    )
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
    more = "".join(
        f"<p>{item}</p>" if item.startswith("<") or item.startswith("Guía") or item.startswith("Guías") or "href=" in item
        else f"<p>{e(item)}</p>"
        for item in data["more"]
    )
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
        {facts_html(data["facts"])}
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
            {warn_box}
          </div>
          <dl class="c-dl">{dl}</dl>
        </div>
      </section>
      <section class="c-sec" id="plata">
        <span id="como-retirar"></span>
        <h2>{e(data["pays_title"])}</h2>
        {pays}
        {pays_none}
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

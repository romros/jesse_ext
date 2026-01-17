"""
Utilitats per convertir entre formats de Jesse i Dukascopy.
"""
from jesse.enums import timeframes
from dukascopy_python.instruments import (
    INSTRUMENT_FX_MAJORS_EUR_USD,
    INSTRUMENT_FX_MAJORS_GBP_USD,
    INSTRUMENT_FX_MAJORS_USD_JPY,
    INSTRUMENT_FX_MAJORS_USD_CHF,
    INSTRUMENT_FX_MAJORS_AUD_USD,
    INSTRUMENT_FX_MAJORS_USD_CAD,
    INSTRUMENT_FX_MAJORS_NZD_USD,
    INSTRUMENT_FX_CROSSES_EUR_JPY,
    INSTRUMENT_FX_CROSSES_GBP_JPY,
    INSTRUMENT_FX_CROSSES_EUR_GBP,
    INSTRUMENT_FX_CROSSES_EUR_CHF,
    INSTRUMENT_FX_CROSSES_AUD_JPY,
    INSTRUMENT_FX_CROSSES_USD_ZAR,
    INSTRUMENT_FX_CROSSES_EUR_AUD,
    INSTRUMENT_FX_CROSSES_GBP_AUD,
    INSTRUMENT_FX_CROSSES_EUR_CAD,
    INSTRUMENT_FX_CROSSES_AUD_CAD,
    INSTRUMENT_FX_CROSSES_GBP_CAD,
    INSTRUMENT_FX_CROSSES_NZD_JPY,
    INSTRUMENT_FX_CROSSES_USD_MXN,
)


# Mapeig de símbols de Jesse a instruments de Dukascopy
SYMBOL_TO_INSTRUMENT = {
    'EUR-USD': INSTRUMENT_FX_MAJORS_EUR_USD,
    'GBP-USD': INSTRUMENT_FX_MAJORS_GBP_USD,
    'USD-JPY': INSTRUMENT_FX_MAJORS_USD_JPY,
    'USD-CHF': INSTRUMENT_FX_MAJORS_USD_CHF,
    'AUD-USD': INSTRUMENT_FX_MAJORS_AUD_USD,
    'USD-CAD': INSTRUMENT_FX_MAJORS_USD_CAD,
    'NZD-USD': INSTRUMENT_FX_MAJORS_NZD_USD,
    'EUR-JPY': INSTRUMENT_FX_CROSSES_EUR_JPY,
    'GBP-JPY': INSTRUMENT_FX_CROSSES_GBP_JPY,
    'EUR-GBP': INSTRUMENT_FX_CROSSES_EUR_GBP,
    'EUR-CHF': INSTRUMENT_FX_CROSSES_EUR_CHF,
    'AUD-JPY': INSTRUMENT_FX_CROSSES_AUD_JPY,
    'USD-ZAR': INSTRUMENT_FX_CROSSES_USD_ZAR,
    'EUR-AUD': INSTRUMENT_FX_CROSSES_EUR_AUD,
    'GBP-AUD': INSTRUMENT_FX_CROSSES_GBP_AUD,
    'EUR-CAD': INSTRUMENT_FX_CROSSES_EUR_CAD,
    'AUD-CAD': INSTRUMENT_FX_CROSSES_AUD_CAD,
    'GBP-CAD': INSTRUMENT_FX_CROSSES_GBP_CAD,
    'NZD-JPY': INSTRUMENT_FX_CROSSES_NZD_JPY,
    'USD-MXN': INSTRUMENT_FX_CROSSES_USD_MXN,
}


def jesse_symbol_to_dukascopy(symbol: str):
    """
    Converteix símbol de Jesse (ex: 'GBP-JPY') a instrument de Dukascopy.
    
    Args:
        symbol: Símbol de Jesse (ex: 'GBP-JPY', 'EUR-USD')
    
    Returns:
        Instrument de Dukascopy (ex: INSTRUMENT_FX_CROSSES_GBP_JPY)
    
    Raises:
        ValueError: Si el símbol no està suportat
    """
    symbol_upper = symbol.upper()
    if symbol_upper not in SYMBOL_TO_INSTRUMENT:
        raise ValueError(
            f'Símbol {symbol} no està suportat. Símbols disponibles: {list(SYMBOL_TO_INSTRUMENT.keys())}'
        )
    return SYMBOL_TO_INSTRUMENT[symbol_upper]


def timeframe_to_dukascopy_interval(timeframe: str):
    """
    Converteix timeframe de Jesse a interval de Dukascopy.
    
    Args:
        timeframe: Timeframe de Jesse (ex: '1m', '5m', '1h', '1d')
    
    Returns:
        Interval de Dukascopy (ex: INTERVAL_MIN_1, INTERVAL_HOUR_1)
    
    Raises:
        ValueError: Si el timeframe no està suportat
    """
    import dukascopy_python
    
    mapping = {
        timeframes.MINUTE_1: dukascopy_python.INTERVAL_MIN_1,
        timeframes.MINUTE_5: dukascopy_python.INTERVAL_MIN_5,
        timeframes.MINUTE_15: dukascopy_python.INTERVAL_MIN_15,
        timeframes.MINUTE_30: dukascopy_python.INTERVAL_MIN_30,
        timeframes.HOUR_1: dukascopy_python.INTERVAL_HOUR_1,
        timeframes.HOUR_4: dukascopy_python.INTERVAL_HOUR_4,
        timeframes.DAY_1: dukascopy_python.INTERVAL_DAY_1,
        timeframes.WEEK_1: dukascopy_python.INTERVAL_WEEK_1,
        timeframes.MONTH_1: dukascopy_python.INTERVAL_MONTH_1,
    }
    
    if timeframe not in mapping:
        raise ValueError(
            f'Timeframe {timeframe} no està suportat. Timeframes disponibles: {list(mapping.keys())}'
        )
    
    return mapping[timeframe]


def convert_timestamp_to_ms(timestamp) -> int:
    """
    Converteix pandas Timestamp a milliseconds (int).
    
    Args:
        timestamp: pandas Timestamp o datetime
    
    Returns:
        Timestamp en milliseconds (int)
    """
    if hasattr(timestamp, 'timestamp'):
        return int(timestamp.timestamp() * 1000)
    elif hasattr(timestamp, 'to_pydatetime'):
        return int(timestamp.to_pydatetime().timestamp() * 1000)
    else:
        # Fallback per datetime
        return int(timestamp.timestamp() * 1000)


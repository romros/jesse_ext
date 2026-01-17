from jesse.enums import timeframes


def timeframe_to_interval(timeframe: str) -> str:
    """
    Converteix timeframe de Jesse a interval de yfinance
    
    Args:
        timeframe: Timeframe de Jesse (ex: '1m', '5m', '1h', '1d')
    
    Returns:
        Interval de yfinance (ex: '1m', '5m', '1h', '1d')
    """
    if timeframe == timeframes.MINUTE_1:
        return '1m'
    elif timeframe == timeframes.MINUTE_3:
        return '3m'
    elif timeframe == timeframes.MINUTE_5:
        return '5m'
    elif timeframe == timeframes.MINUTE_15:
        return '15m'
    elif timeframe == timeframes.MINUTE_30:
        return '30m'
    elif timeframe == timeframes.MINUTE_45:
        return '45m'
    elif timeframe == timeframes.HOUR_1:
        return '1h'
    elif timeframe == timeframes.HOUR_2:
        return '2h'
    elif timeframe == timeframes.HOUR_3:
        return '3h'
    elif timeframe == timeframes.HOUR_4:
        return '4h'
    elif timeframe == timeframes.HOUR_6:
        return '6h'
    elif timeframe == timeframes.HOUR_8:
        return '8h'
    elif timeframe == timeframes.HOUR_12:
        return '12h'
    elif timeframe == timeframes.DAY_1:
        return '1d'  # yfinance usa '1d' però Jesse usa '1D'
    elif timeframe == timeframes.DAY_3:
        return '3d'
    elif timeframe == timeframes.WEEK_1:
        return '1wk'
    elif timeframe == timeframes.MONTH_1:
        return '1mo'
    else:
        raise ValueError(f'Invalid timeframe: {timeframe}')


def jesse_symbol_to_yahoo(symbol: str) -> str:
    """
    Converteix símbol de Jesse (GBP-JPY) a símbol de Yahoo Finance (GBPJPY=X)
    
    Args:
        symbol: Símbol de Jesse (ex: 'GBP-JPY', 'EUR-USD')
    
    Returns:
        Símbol de Yahoo Finance (ex: 'GBPJPY=X', 'EURUSD=X')
    """
    # Eliminar guions i afegir =X per forex
    yahoo_symbol = symbol.replace('-', '') + '=X'
    return yahoo_symbol.upper()


def yahoo_symbol_to_jesse(yahoo_symbol: str) -> str:
    """
    Converteix símbol de Yahoo Finance a símbol de Jesse
    
    Args:
        yahoo_symbol: Símbol de Yahoo Finance (ex: 'GBPJPY=X')
    
    Returns:
        Símbol de Jesse (ex: 'GBP-JPY')
    """
    # Eliminar =X i afegir guió
    symbol = yahoo_symbol.replace('=X', '').upper()
    # Afegir guió després del tercer caràcter (assumint format XXXYYY)
    if len(symbol) == 6:
        return f"{symbol[:3]}-{symbol[3:]}"
    return symbol


def convert_timestamp_to_ms(timestamp) -> int:
    """
    Converteix pandas Timestamp a milliseconds (int).
    Compatible amb yfinance 1.0.
    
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


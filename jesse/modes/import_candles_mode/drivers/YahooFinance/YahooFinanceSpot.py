from datetime import datetime
from typing import Union, List

import jesse.helpers as jh
from jesse.modes.import_candles_mode.drivers.interface import CandleExchange
from jesse.enums import exchanges
from .yahoo_utils import timeframe_to_interval, jesse_symbol_to_yahoo, convert_timestamp_to_ms


class YahooFinanceSpot(CandleExchange):
    def __init__(self) -> None:
        super().__init__(
            name=exchanges.YAHOO_FINANCE_SPOT,
            count=1000,  # yfinance pot retornar moltes candles
            rate_limit_per_second=2.0,  # Conservador: 2 req/seg
            backup_exchange_class=None
        )
        
        try:
            import yfinance as yf
            self.yf = yf
            # Verificar versió (opcional, només per informació)
            try:
                version = yf.__version__.split('.')
                if int(version[0]) < 1:
                    # Versió antiga, però continuem
                    pass
            except:
                pass
        except ImportError:
            raise ImportError(
                "yfinance no està instal·lat. Instal·lar amb: pip install yfinance>=1.0.0"
            )

    def _get_ticker(self, symbol: str):
        """Obtenir objecte Ticker de yfinance"""
        yahoo_symbol = jesse_symbol_to_yahoo(symbol)
        return self.yf.Ticker(yahoo_symbol)

    def get_starting_time(self, symbol: str) -> int:
        """
        Retorna el timestamp inicial disponible per al símbol.
        Per forex majors, retornem una data fixa (2003-12-01 per GBPJPY).
        Per altres, provem de consultar Yahoo Finance.
        
        :param symbol: str
        :return: int (timestamp en milliseconds)
        """
        # Dates inicials conegudes per majors forex pairs
        starting_dates = {
            'GBP-JPY': '2003-12-01',
            'EUR-USD': '2000-01-01',
            'USD-JPY': '2000-01-01',
            'GBP-USD': '2000-01-01',
            'EUR-JPY': '2000-01-01',
            'AUD-USD': '2000-01-01',
            'USD-CAD': '2000-01-01',
            'USD-CHF': '2000-01-01',
            'NZD-USD': '2000-01-01',
        }
        
        if symbol in starting_dates:
            date_str = starting_dates[symbol]
            dt = datetime.strptime(date_str, '%Y-%m-%d')
            # Convertir a timestamp UTC en milliseconds
            timestamp = int(dt.timestamp() * 1000)
            return timestamp
        
        # Si no està a la llista, provar de consultar Yahoo Finance
        try:
            ticker = self._get_ticker(symbol)
            hist = ticker.history(period="max", interval="1d")
            if not hist.empty:
                first_date = hist.index[0]
                # Convertir pandas Timestamp a Unix timestamp (milliseconds)
                timestamp = int(first_date.timestamp() * 1000)
                return timestamp
        except Exception:
            pass
        
        # Fallback: retornar data per defecte (2000-01-01)
        dt = datetime(2000, 1, 1)
        return int(dt.timestamp() * 1000)

    def fetch(self, symbol: str, start_timestamp: int, timeframe: str = '1m') -> Union[List[dict], None]:
        """
        Obté candles de Yahoo Finance per al símbol i timeframe especificats.
        Usa yfinance 1.0 amb millor gestió d'errors i timestamps.
        
        :param symbol: Símbol de Jesse (ex: 'GBP-JPY')
        :param start_timestamp: Timestamp inicial en milliseconds
        :param timeframe: Timeframe de Jesse (ex: '1m', '1h', '1d')
        :return: Llista de dicts amb candles en format Jesse
        """
        try:
            ticker = self._get_ticker(symbol)
            interval = timeframe_to_interval(timeframe)
            
            # Convertir timestamps de milliseconds a datetime
            start_dt = datetime.fromtimestamp(start_timestamp / 1000)
            # Calcular end_timestamp basat en count i timeframe
            timeframe_minutes = jh.timeframe_to_one_minutes(timeframe)
            end_timestamp = start_timestamp + (self.count - 1) * timeframe_minutes * 60 * 1000
            end_dt = datetime.fromtimestamp(end_timestamp / 1000)
            
            # Fer petició a Yahoo Finance amb yfinance 1.0
            # yfinance 1.0 accepta datetime directament
            hist = ticker.history(start=start_dt, end=end_dt, interval=interval)
            
            # Si està buit, provar amb period com a fallback
            if hist.empty:
                # Calcular dies aproximats
                days = max(1, int((end_timestamp - start_timestamp) / (1000 * 60 * 60 * 24)) + 1)
                period = f"{min(days, 730)}d"  # Màxim 2 anys
                hist = ticker.history(period=period, interval=interval)
                # Filtrar per dates desitjades (assegurar compatibilitat de timezone)
                if not hist.empty:
                    # Normalitzar timezone del DataFrame index
                    if hist.index.tz is not None:
                        hist.index = hist.index.tz_convert('UTC')
                    # Assegurar que start_dt i end_dt siguin timezone-aware
                    from datetime import timezone
                    if start_dt.tzinfo is None:
                        start_dt = start_dt.replace(tzinfo=timezone.utc)
                    if end_dt.tzinfo is None:
                        end_dt = end_dt.replace(tzinfo=timezone.utc)
                    hist = hist[(hist.index >= start_dt) & (hist.index <= end_dt)]
            
            if hist.empty:
                return []
            
            # Convertir DataFrame a llista de dicts en format Jesse
            candles = []
            for idx, row in hist.iterrows():
                # Convertir pandas Timestamp a milliseconds
                timestamp_ms = convert_timestamp_to_ms(idx)
                
                candle = {
                    'id': jh.generate_unique_id(),
                    'exchange': self.name,
                    'symbol': symbol,
                    'timeframe': timeframe,
                    'timestamp': timestamp_ms,
                    'open': float(row['Open']),
                    'close': float(row['Close']),
                    'high': float(row['High']),
                    'low': float(row['Low']),
                    'volume': float(row.get('Volume', 0))  # Forex normalment té volum 0
                }
                candles.append(candle)
            
            return candles
            
        except Exception as e:
            # Si hi ha error, llençar excepció amb missatge clar
            error_msg = f"Error obtenint candles de Yahoo Finance per {symbol}: {str(e)}"
            jh.error(error_msg)
            raise ConnectionError(error_msg)

    def get_available_symbols(self) -> list:
        """
        Retorna llista de símbols forex disponibles.
        Com que Yahoo Finance no proporciona una API oficial per llistar símbols,
        retornem una llista de majors forex pairs.
        
        :return: Llista de símbols en format Jesse
        """
        # Majors forex pairs disponibles a Yahoo Finance
        major_pairs = [
            'EUR-USD',
            'GBP-USD',
            'USD-JPY',
            'USD-CHF',
            'AUD-USD',
            'USD-CAD',
            'NZD-USD',
            'EUR-JPY',
            'GBP-JPY',
            'EUR-GBP',
            'EUR-CHF',
            'AUD-JPY',
            'USD-ZAR',
            'EUR-AUD',
            'GBP-AUD',
            'EUR-CAD',
            'AUD-CAD',
            'GBP-CAD',
            'NZD-JPY',
            'USD-MXN',
        ]
        
        return major_pairs


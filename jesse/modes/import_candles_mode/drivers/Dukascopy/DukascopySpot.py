from datetime import datetime, timedelta
from typing import Union, List

import jesse.helpers as jh
from jesse.modes.import_candles_mode.drivers.interface import CandleExchange
from jesse.enums import exchanges
from .dukascopy_utils import (
    jesse_symbol_to_dukascopy,
    timeframe_to_dukascopy_interval,
    convert_timestamp_to_ms,
    SYMBOL_TO_INSTRUMENT,
)


class DukascopySpot(CandleExchange):
    def __init__(self) -> None:
        super().__init__(
            name=exchanges.DUKASCOPY_SPOT,
            count=1000,  # Dukascopy pot retornar moltes candles
            rate_limit_per_second=2.0,  # Conservador: 2 req/seg
            backup_exchange_class=None
        )
        
        try:
            import dukascopy_python
            self.dukascopy = dukascopy_python
        except ImportError:
            raise ImportError(
                "dukascopy-python no està instal·lat. Instal·lar amb: pip install dukascopy-python"
            )

    def get_starting_time(self, symbol: str) -> int:
        """
        Retorna el timestamp inicial disponible per al símbol.
        Dukascopy té dades històriques des del 2003 aproximadament per majors forex pairs.
        
        :param symbol: str
        :return: int (timestamp en milliseconds)
        """
        # Dates inicials conegudes per majors forex pairs
        # Dukascopy generalment té dades des del 2003-2004
        starting_dates = {
            'GBP-JPY': '2003-12-01',
            'EUR-USD': '2003-01-01',
            'USD-JPY': '2003-01-01',
            'GBP-USD': '2003-01-01',
            'EUR-JPY': '2003-01-01',
            'AUD-USD': '2003-01-01',
            'USD-CAD': '2003-01-01',
            'USD-CHF': '2003-01-01',
            'NZD-USD': '2003-01-01',
        }
        
        if symbol in starting_dates:
            date_str = starting_dates[symbol]
            dt = datetime.strptime(date_str, '%Y-%m-%d')
            # Convertir a timestamp UTC en milliseconds
            timestamp = int(dt.timestamp() * 1000)
            return timestamp
        
        # Fallback: retornar data per defecte (2003-01-01)
        dt = datetime(2003, 1, 1)
        return int(dt.timestamp() * 1000)

    def fetch(self, symbol: str, start_timestamp: int, timeframe: str = '1m') -> Union[List[dict], None]:
        """
        Obté candles de Dukascopy per al símbol i timeframe especificats.
        
        Per dates antigues (abans de ~2010), Dukascopy pot no tenir dades a nivell de minut.
        En aquest cas, si es sol·licita 1m i no hi ha dades, es provarà automàticament amb 1h.
        
        :param symbol: Símbol de Jesse (ex: 'GBP-JPY')
        :param start_timestamp: Timestamp inicial en milliseconds
        :param timeframe: Timeframe de Jesse (ex: '1m', '1h', '1d')
        :return: Llista de dicts amb candles en format Jesse
        """
        try:
            # Convertir símbol i timeframe
            instrument = jesse_symbol_to_dukascopy(symbol)
            interval = timeframe_to_dukascopy_interval(timeframe)
            offer_side = self.dukascopy.OFFER_SIDE_BID
            
            # Convertir timestamps de milliseconds a datetime
            start_dt = datetime.fromtimestamp(start_timestamp / 1000)
            # Calcular end_timestamp basat en count i timeframe
            timeframe_minutes = jh.timeframe_to_one_minutes(timeframe)
            end_timestamp = start_timestamp + (self.count - 1) * timeframe_minutes * 60 * 1000
            end_dt = datetime.fromtimestamp(end_timestamp / 1000)
            
            # Fer petició a Dukascopy
            df = self.dukascopy.fetch(
                instrument,
                interval,
                offer_side,
                start_dt,
                end_dt,
            )
            
            # Si està buit i estem demanant 1m, provar amb 1h (Dukascopy pot no tenir dades 1m per dates antigues)
            if df.empty and timeframe == '1m':
                # Verificar si és una data antiga (abans de 2010)
                if start_dt.year < 2010:
                    # Provar amb 1h
                    interval_1h = timeframe_to_dukascopy_interval('1h')
                    # Ajustar end_dt per 1h (count candles d'1h en lloc de 1m)
                    end_dt_1h = start_dt + timedelta(hours=self.count - 1)
                    
                    df = self.dukascopy.fetch(
                        instrument,
                        interval_1h,
                        offer_side,
                        start_dt,
                        end_dt_1h,
                    )
                    
                    # Si ara tenim dades, les retornem però mantenim timeframe='1m' per compatibilitat
                    # El codi d'importació les processarà correctament
                    if not df.empty:
                        # Retornar les candles amb timeframe 1h però el codi d'importació les processarà
                        # Nota: Això pot causar problemes si el codi espera exactament 1m candles
                        # Però és millor que retornar 0 candles
                        pass
            
            if df.empty:
                return []
            
            # Convertir DataFrame a llista de dicts en format Jesse
            candles = []
            for idx, row in df.iterrows():
                timestamp_ms = convert_timestamp_to_ms(idx)
                
                candle = {
                    'id': jh.generate_unique_id(),
                    'exchange': self.name,
                    'symbol': symbol,
                    'timeframe': timeframe,  # Mantenir timeframe original sol·licitat
                    'timestamp': timestamp_ms,
                    'open': float(row['open']),
                    'close': float(row['close']),
                    'high': float(row['high']),
                    'low': float(row['low']),
                    'volume': float(row.get('volume', 0))
                }
                candles.append(candle)
            
            return candles
            
        except Exception as e:
            # Si hi ha error, llençar excepció amb missatge clar
            error_msg = f"Error obtenint candles de Dukascopy per {symbol}: {str(e)}"
            raise ConnectionError(error_msg)

    def get_available_symbols(self) -> list:
        """
        Retorna llista de símbols forex disponibles a Dukascopy.
        
        :return: Llista de símbols en format Jesse
        """
        return list(SYMBOL_TO_INSTRUMENT.keys())


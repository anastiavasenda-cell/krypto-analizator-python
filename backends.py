import requests
import pandas as pd
import numpy as np


def pobierz_dane_krypto(coin_id="bitcoin", dni=30):
    """
    Łączy się z publicznym API CoinGecko w celu pobrania historycznych danych rynkowych.
    Zwraca dane w formacie JSON zawierające ceny, kapitalizację rynkową oraz wolumen.
    """
    # Budowa dynamicznego adresu URL na podstawie wybranej kryptowaluty (coin_id)
    url = f"https://api.coingecko.com/api/v3/coins/{coin_id}/market_chart"

    # Parametry zapytania GET: waluta USD, zakres dni oraz interwał
    parametry = {
        'vs_currency': 'usd',
        'days': dni,
        'interval': 'daily'
    }

    try:
        # Wysłanie zapytania z limitem czasu na 10 sekund, aby uniknąć zawieszenia programu
        odpowiedz = requests.get(url, params=parametry, timeout=10)

        # Kod 200 oznacza sukces
        if odpowiedz.status_code == 200:
            return odpowiedz.json()  # Zwracamy sparsowany słownik Pythona
        else:
            print(f"Błąd API: Otrzymano kod statusu {odpowiedz.status_code}")
            return None

    except requests.exceptions.RequestException as e:
        # Przechwycenie błędów sieciowych
        print(f"Wystąpił błąd podczas połączenia z API: {e}")
        return None


def przygotuj_i_analizuj_dane(surowe_dane):
    """
    Przekształca surowy plik JSON z API w obiekty DataFrame biblioteki Pandas.
    Następnie przy pomocy Numpy wylicza statystyki (ROI, zmienność, SMA).
    """
    # Weryfikacja, czy dane wejściowe nie są puste i zawierają klucz 'prices'
    if not surowe_dane or 'prices' not in surowe_dane:
        return None, None

    # CZYSZCZENIE I TRANSFORMACJA DANYCH

    # API zwraca listy w formacie [timestamp, wartość]. Zamieniamy je na tabele (DataFrame)
    df_ceny = pd.DataFrame(surowe_dane['prices'], columns=['Timestamp', 'Cena'])
    df_wolumen = pd.DataFrame(surowe_dane['total_volumes'], columns=['Timestamp', 'Wolumen'])

    # Połączenie obu tabel na podstawie wspólnego znacznika czasu (Timestamp)
    df = pd.merge(df_ceny, df_wolumen, on='Timestamp')

    # Konwersja czasu UNIX na czytelną datę kalendarzową (RRRR-MM-DD)
    df['Data'] = pd.to_datetime(df['Timestamp'], unit='ms').dt.date

    # Usunięcie niepotrzebnej już kolumny 'Timestamp' w celu optymalizacji pamięci
    df = df.drop(columns=['Timestamp'])

    # Zmiana kolejności kolumn dla lepszej czytelności struktury danych
    df = df[['Data', 'Cena', 'Wolumen']]

    # ANALIZA MATEMATYCZNA

    # Obliczenie procentowej zmiany ceny z dnia na dzień
    df['Zmiana_Procentowa'] = df['Cena'].pct_change()

    # Wyciągnięcie podstawowych wartości statystycznych
    cena_min = df['Cena'].min()
    cena_max = df['Cena'].max()
    cena_srednia = df['Cena'].mean()
    sredni_wolumen = df['Wolumen'].mean()

    # Zlokalizowanie indeksów dla wartości skrajnych, by przypisać im konkretne daty
    data_min = df.loc[df['Cena'].idxmin(), 'Data']
    data_max = df.loc[df['Cena'].idxmax(), 'Data']

    #Obliczenie stopy zwrotu z inwestycji (ROI) w badanym okresie
    cena_poczatkowa = df['Cena'].iloc[0]
    cena_koncowa = df['Cena'].iloc[-1]
    roi = ((cena_koncowa - cena_poczatkowa) / cena_poczatkowa) * 100

    # Użycie odchylenia standardowego z Numpy do określenia zmienności rynkowej
    # Ignorujemy wartości NaN powstałe w pierwszym wierszu po użyciu pct_change()
    zmiennosc_rynkowa = np.std(df['Zmiana_Procentowa'].dropna()) * 100

    # Prosta Średnia Krocząca (SMA)
    # Używamy metody rolling, która wygładza trend cenowy, licząc średnią z ostatnich 7 dni
    df['SMA_7'] = df['Cena'].rolling(window=7).mean()

    # Zebranie wyliczonych wskaźników do słownika, który zostanie wysłany do interfejsu
    statystyki = {
        'cena_min': round(cena_min, 2),
        'data_min': data_min,
        'cena_max': round(cena_max, 2),
        'data_max': data_max,
        'cena_srednia': round(cena_srednia, 2),
        'sredni_wolumen': round(sredni_wolumen, 2),
        'roi_procent': round(roi, 2),
        'zmiennosc_ryzyko': round(zmiennosc_rynkowa, 4)
    }

    return df, statystyki
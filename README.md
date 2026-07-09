# 📈 Panel Analizy Kryptowalut

Interaktywna aplikacja desktopowa napisana w języku Python, służąca do dynamicznej analizy i wizualizacji danych z rynku kryptowalut. Projekt zaliczeniowy demonstrujący wykorzystanie nowoczesnych bibliotek do przetwarzania danych (Data Science).

## 🚀 Funkcjonalności

* **Pobieranie danych na żywo:** Integracja z darmowym API CoinGecko (`requests`).
* **Wybór aktywów i czasu:** Możliwość analizy m.in. Bitcoin, Ethereum, Solana w przedziałach 30, 90 lub 365 dni.
* **Analiza statystyczna:** Automatyczne wyliczanie ekstremów cenowych, średniego wolumenu, stopy zwrotu (ROI) oraz rynkowego ryzyka (odchylenie standardowe).
* **Wizualizacja:** Dynamiczne generowanie wykresów z możliwością nałożenia 7-dniowej prostej średniej kroczącej (SMA).
* **Nowoczesny interfejs:** Aplikacja okienkowa (GUI) w estetyce Dark Mode.

## 🛠️ Wykorzystane technologie

* **Język:** Python 3
* **Interfejs graficzny:** Tkinter
* **Przetwarzanie danych:** Pandas, NumPy
* **Wizualizacja:** Matplotlib (`FigureCanvasTkAgg`)
* **Komunikacja sieciowa:** Requests

## 📂 Struktura projektu

Architektura aplikacji opiera się na rozdzieleniu warstwy prezentacji od logiki biznesowej:
* `main.py` - plik główny odpowiadający za interfejs użytkownika (Tkinter) oraz renderowanie wykresów (Matplotlib).
* `backends.py` - moduł pobierający dane z API oraz przeprowadzający obliczenia matematyczne (Pandas/NumPy).

## 💻 Jak uruchomić projekt?

1. Upewnij się, że masz zainstalowanego Pythona.
2. Zainstaluj wymagane biblioteki za pomocą menedżera pakietów `pip`:
   ```bash
   pip install pandas numpy matplotlib requests
3. Uruchom plik główny main.py